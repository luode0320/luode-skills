package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"go/ast"
	"go/importer"
	"go/token"
	"go/types"
	"io"
	"os"
	"os/exec"
	"strconv"
)

type exportInfo struct {
	ImportPath string
	Export     string
}

// checkTypes 解析证据文件使用的导入包及符号类型。
// [参数] fileset：证据文件位置集合；file：证据文件语法树。
// [返回] 类型绑定与无法解析时的错误。
// 最近修改时间：2026-12-01 校验实际符号身份。
func checkTypes(fileset *token.FileSet, file *ast.File) (*types.Info, error) {
	imports := []string{}
	for _, item := range file.Imports {
		name, err := strconv.Unquote(item.Path.Value)
		if err != nil {
			return nil, err
		}
		imports = append(imports, name)
	}
	exports, err := packageExports(imports)
	if err != nil {
		return nil, err
	}
	info := &types.Info{Defs: map[*ast.Ident]types.Object{}, Uses: map[*ast.Ident]types.Object{}}
	config := types.Config{Importer: importer.ForCompiler(fileset, "gc", func(path string) (io.ReadCloser, error) {
		if filename := exports[path]; filename != "" {
			return os.Open(filename)
		}
		return nil, fmt.Errorf("缺少类型信息：%s", path)
	})}
	if _, err := config.Check("micro-evidence", fileset, []*ast.File{file}, info); err != nil {
		return nil, err
	}
	return info, nil
}

// packageExports 离线获取导入包及其依赖的类型导出文件。
// [参数] imports：导入路径列表。
// [返回] 导入路径到导出文件的映射及错误。
// 最近修改时间：2026-12-01 使用当前模块的实际类型。
func packageExports(imports []string) (map[string]string, error) {
	exports := map[string]string{}
	if len(imports) == 0 {
		return exports, nil
	}
	args := append([]string{"list", "-deps", "-export", "-json"}, imports...)
	command := exec.Command("go", args...)
	command.Env = append(os.Environ(), "GOPROXY=off", "GOSUMDB=off", "GOTOOLCHAIN=local", "GOWORK=off")
	output, err := command.Output()
	if err != nil {
		return nil, err
	}
	decoder := json.NewDecoder(bytes.NewReader(output))
	for {
		var item exportInfo
		if err := decoder.Decode(&item); err != nil {
			if err == io.EOF {
				return exports, nil
			}
			return nil, err
		}
		if item.Export != "" {
			exports[item.ImportPath] = item.Export
		}
	}
}
