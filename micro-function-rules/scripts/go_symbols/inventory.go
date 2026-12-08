package main

import (
	"go/ast"
	"go/types"
	"path/filepath"
	"slices"
	"strings"
)

type location struct {
	File   string `json:"file"`
	Line   int    `json:"line"`
	Column int    `json:"column"`
}

type use struct {
	Caller   string   `json:"caller"`
	Origin   location `json:"origin"`
	Location location `json:"location"`
}

type scan struct {
	Module        string           `json:"module"`
	Packages      int              `json:"packages"`
	Files         int              `json:"files"`
	Declarations  []declaration    `json:"declarations"`
	Uses          map[string][]use `json:"uses"`
	Globals       map[string][]use `json:"globals"`
	GlobalWrites  map[string][]use `json:"global_writes"`
	InterfaceUses map[string][]use `json:"interface_uses"`
	Reflection    []string         `json:"reflection"`
}

type declarationCollector struct {
	workspace *workspace
	info      *types.Info
	result    *scan
}

// inventory 生成当前生产 Go 包的声明与引用盘点。
// [参数] root：Go 模块根目录。
// [返回] 盘点结果及加载错误。
// 最近修改时间：2026-11-26 17:45:00 附带记录可能访问具体方法的接口引用。
func inventory(root string) (scan, error) {
	// 1. 加载 Go 包及接口方法引用记录。
	w, err := loadWorkspace(root)
	if err != nil {
		return scan{}, err
	}
	result := scan{Module: w.module, Packages: len(w.packages), Uses: make(map[string][]use), Globals: make(map[string][]use), GlobalWrites: make(map[string][]use), InterfaceUses: make(map[string][]use), Reflection: []string{}}
	// 2. 收集生产声明及其直接类型引用。
	for _, pkg := range w.packages {
		checked, err := w.checkPackage(pkg)
		if err != nil {
			return scan{}, err
		}
		result.Files += len(checked.files)
		collector := declarationCollector{workspace: w, info: checked.info, result: &result}
		for _, file := range checked.files {
			for _, imp := range file.Imports {
				if imp.Path.Value == `"reflect"` {
					position := w.fileSet.Position(imp.Pos())
					if relative, relErr := filepath.Rel(w.root, position.Filename); relErr == nil {
						result.Reflection = append(result.Reflection, filepath.ToSlash(relative))
					}
				}
			}
			for _, node := range file.Decls {
				collector.collect(node)
			}
		}
	}
	slices.SortFunc(result.Declarations, func(a, b declaration) int { return strings.Compare(a.Symbol, b.Symbol) })
	return result, nil
}

// collect 用声明作为调用方，记录方法、闭包内调用和包级函数值。
// [参数] node：当前声明。
// [返回] 无。
// 最近修改时间：2026-11-26 17:45:00 单独记录接口方法引用，保留完整的原始类型引用。
func (collector declarationCollector) collect(node ast.Decl) {
	// 1. 定位作为来源的函数或包级声明。
	w, info, result := collector.workspace, collector.info, collector.result
	pos := w.fileSet.Position(node.Pos())
	file, _ := filepath.Rel(w.root, pos.Filename)
	origin := location{File: filepath.ToSlash(file), Line: pos.Line, Column: pos.Column}
	caller := "<包级声明>"
	if fn, ok := node.(*ast.FuncDecl); ok {
		// 1.1 记录稳定符号和纯转发目标。
		object := info.Defs[fn.Name].(*types.Func)
		caller = w.symbol(object)
		signature := object.Signature()
		item := declaration{
			Name: object.Name(), Package: w.localPackage(object.Pkg().Path()), Receiver: receiverName(object), Symbol: caller,
			Location: origin, Lines: w.fileSet.Position(fn.End()).Line - origin.Line + 1,
			FileLines:  w.fileSet.File(fn.Pos()).LineCount(),
			Parameters: signature.Params().Len(), Results: signature.Results().Len(), Doc: fn.Doc.Text(),
			Tokens:      declarationTokens(w.fileSet, fn),
			UtilitySafe: utilitySafe(fn, info),
		}
		if target := forwardTarget(fn, info); target != nil {
			item.Version = w.symbol(target)
		}
		result.Declarations = append(result.Declarations, item)
		collector.collectGlobalWrites(fn.Body, use{Origin: origin, Caller: caller})
	}
	// 2. 保留类型直接绑定，并标识运行时可能派发到具体方法的引用。
	ast.Inspect(node, func(current ast.Node) bool {
		// 2.1 将已解析标识符归属到真实的源码位置。
		identifier, ok := current.(*ast.Ident)
		if !ok {
			return true
		}
		if variable, ok := info.Uses[identifier].(*types.Var); ok && variable.Pkg() != nil && variable.Parent() == variable.Pkg().Scope() && w.localPackage(variable.Pkg().Path()) != variable.Pkg().Path() {
			position := w.fileSet.Position(identifier.Pos())
			key := w.localPackage(variable.Pkg().Path()) + "." + variable.Name()
			result.Globals[key] = append(result.Globals[key], use{Caller: caller, Origin: origin,
				Location: location{File: origin.File, Line: position.Line, Column: position.Column}})
		}
		target, ok := info.Uses[identifier].(*types.Func)
		if ok && target.Pkg() != nil {
			if receiver := target.Signature().Recv(); receiver != nil && types.IsInterface(receiver.Type()) {
				position := w.fileSet.Position(identifier.Pos())
				key := w.symbol(target)
				result.InterfaceUses[key] = append(result.InterfaceUses[key], use{
					Caller: caller, Origin: origin, Location: location{File: origin.File, Line: position.Line, Column: position.Column},
				})
			}
		}
		if ok && target.Pkg() != nil && w.localPackage(target.Pkg().Path()) != target.Pkg().Path() {
			// 2.1.1 区分直接绑定和接口动态派发。
			key := w.symbol(target)
			position := w.fileSet.Position(identifier.Pos())
			reference := use{
				Caller: caller, Origin: origin, Location: location{File: origin.File, Line: position.Line, Column: position.Column},
			}
			result.Uses[key] = append(result.Uses[key], reference)
		}
		return true
	})
}

// localPackage 将本模块包缩写为稳定的项目相对导入路径。
// [参数] full：Go 导入路径。
// [返回] 模块相对路径或外部包原路径。
// 最近修改时间：2026-11-26 固定盘点符号的包身份。
func (w *workspace) localPackage(full string) string {
	if full == w.module {
		return "."
	}
	return strings.TrimPrefix(full, w.module+"/")
}

// symbol 区分同名跨包函数及不同接收者的方法。
// [参数] fn：Go 类型系统解析到的函数对象。
// [返回] 带包和可选接收者的符号名。
// 最近修改时间：2026-11-26 统一声明与跨包引用身份。
func (w *workspace) symbol(fn *types.Func) string {
	fn = fn.Origin()
	name := fn.Name()
	if receiver := receiverName(fn); receiver != "" {
		name = receiver + "." + name
	}
	return w.localPackage(fn.Pkg().Path()) + "." + name
}

// receiverName 提取方法的接收者声明类型。
// [参数] fn：声明函数对象。
// [返回] 接收者基本类型名，普通函数返回空。
// 最近修改时间：2026-11-26 指针方法和泛型实例共用其声明身份。
func receiverName(fn *types.Func) string {
	receiver := fn.Signature().Recv()
	if receiver == nil {
		return ""
	}
	kind := receiver.Type()
	if pointer, ok := kind.(*types.Pointer); ok {
		kind = pointer.Elem()
	}
	if named, ok := kind.(*types.Named); ok {
		return named.Obj().Name()
	}
	return types.TypeString(kind, func(*types.Package) string { return "" })
}
