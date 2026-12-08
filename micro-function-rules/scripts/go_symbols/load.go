package main

import (
	"encoding/json"
	"fmt"
	"go/ast"
	"go/importer"
	"go/parser"
	"go/token"
	"go/types"
	"io"
	"os"
	"os/exec"
	"path/filepath"
	"strings"
)

type goPackage struct {
	Dir        string
	ImportPath string
	Export     string
	DepOnly    bool
	GoFiles    []string
	CgoFiles   []string
}

type workspace struct {
	root       string
	module     string
	packages   []goPackage
	exports    map[string]string
	fileSet    *token.FileSet
	dependency types.Importer
}

type checkedPackage struct {
	files []*ast.File
	info  *types.Info
}

// loadWorkspace 取得当前构建范围内的包及依赖类型导出文件。
// [参数] root：Go 模块根目录。
// [返回] 工作区及加载错误。
// 最近修改时间：2026-11-26 以 Go 构建清单确定生产扫描范围。
func loadWorkspace(root string) (*workspace, error) {
	absolute, err := filepath.Abs(root)
	if err != nil {
		return nil, err
	}
	module := exec.Command("go", "list", "-m")
	module.Dir = absolute
	name, err := module.Output()
	if err != nil {
		return nil, fmt.Errorf("读取 Go 模块失败：%w", err)
	}
	moduleName := strings.TrimSpace(string(name))
	packages, err := productionPackages(absolute, moduleName)
	if err != nil {
		return nil, err
	}
	args := append([]string{"list", "-deps", "-export", "-json"}, packages...)
	command := exec.Command("go", args...)
	command.Dir = absolute
	command.Stderr = os.Stderr
	output, err := command.StdoutPipe()
	if err != nil {
		return nil, err
	}
	if err := command.Start(); err != nil {
		return nil, err
	}
	w := &workspace{root: absolute, module: moduleName, exports: map[string]string{}, fileSet: token.NewFileSet()}
	decodeErr := w.readPackages(json.NewDecoder(output))
	if decodeErr != nil {
		output.Close()
	}
	commandErr := command.Wait()
	if decodeErr != nil {
		return nil, decodeErr
	}
	if commandErr != nil {
		return nil, fmt.Errorf("Go 包清单加载失败：%w", commandErr)
	}
	if len(w.packages) == 0 {
		return nil, fmt.Errorf("Go 模块 %s 的生产扫描范围为空", w.module)
	}
	w.dependency = importer.ForCompiler(w.fileSet, "gc", func(path string) (io.ReadCloser, error) {
		if export := w.exports[path]; export != "" {
			return os.Open(export)
		}
		return nil, fmt.Errorf("缺少依赖包 %s 的类型导出文件", path)
	})
	return w, nil
}

// readPackages 读取 Go 原生 JSON 包清单并排除根测试和规则工具。
// [参数] decoder：Go 清单 JSON 解析器。
// [返回] 清单解析错误。
// 最近修改时间：2026-11-26 保留测试包之外的项目生产依赖。
func (w *workspace) readPackages(decoder *json.Decoder) error {
	for {
		var pkg goPackage
		if err := decoder.Decode(&pkg); err != nil {
			if err == io.EOF {
				return nil
			}
			return fmt.Errorf("解析 Go 包清单失败：%w", err)
		}
		if pkg.Export != "" {
			w.exports[pkg.ImportPath] = pkg.Export
		}
		if !pkg.DepOnly && isProductionPackage(w.module, pkg.ImportPath) {
			w.packages = append(w.packages, pkg)
		}
	}
}

// checkPackage 解析当前包文件并解析符号的实际类型身份。
// [参数] pkg：Go 清单中的待检查项目包。
// [返回] 文件 AST、类型信息及错误。
// 最近修改时间：2026-11-26 为跨包同名和方法引用提供类型证据。
func (w *workspace) checkPackage(pkg goPackage) (checkedPackage, error) {
	checked := checkedPackage{info: &types.Info{Defs: map[*ast.Ident]types.Object{}, Uses: map[*ast.Ident]types.Object{}, Types: map[ast.Expr]types.TypeAndValue{}, Selections: map[*ast.SelectorExpr]*types.Selection{}}}
	for _, name := range append(pkg.GoFiles, pkg.CgoFiles...) {
		file, err := parser.ParseFile(w.fileSet, filepath.Join(pkg.Dir, name), nil, parser.ParseComments|parser.SkipObjectResolution)
		if err != nil {
			return checked, err
		}
		checked.files = append(checked.files, file)
	}
	config := types.Config{Importer: w.dependency, FakeImportC: true}
	if _, err := config.Check(pkg.ImportPath, w.fileSet, checked.files, checked.info); err != nil {
		return checked, fmt.Errorf("类型检查 %s 失败：%w", pkg.ImportPath, err)
	}
	return checked, nil
}
