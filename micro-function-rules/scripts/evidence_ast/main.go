package main

import (
	"bytes"
	"encoding/json"
	"flag"
	"fmt"
	"go/ast"
	"go/format"
	"go/parser"
	"go/token"
	"go/types"
	"os"
	"path/filepath"
)

// call 检查入口调用并提取常量实参。
// [参数] expr：调用表达式；wanted：目标入口。
// [返回] 标准化实参与是否匹配。
// 最近修改时间：2026-11-30 对照旧新输入。
func call(expr ast.Expr, wanted target) ([]string, bool) {
	fn, ok := expr.(*ast.CallExpr)
	if !ok || fn.Ellipsis.IsValid() {
		return nil, false
	}
	selector, ok := fn.Fun.(*ast.SelectorExpr)
	if !ok {
		return nil, false
	}
	id, ok := selector.X.(*ast.Ident)
	if !ok {
		return nil, false
	}
	pkg, ok := wanted.info.Uses[id].(*types.PkgName)
	function, valid := wanted.info.Uses[selector.Sel].(*types.Func)
	if !ok || !valid || pkg.Imported().Path() != wanted.path || function.Pkg() == nil || function.Pkg().Path() != wanted.path || function.Name() != wanted.name {
		return nil, false
	}
	args := []string{}
	for _, arg := range fn.Args {
		switch value := arg.(type) {
		case *ast.BasicLit:
		case *ast.Ident:
			if value.Name != "true" && value.Name != "false" && value.Name != "nil" {
				return nil, false
			}
		case *ast.UnaryExpr:
			literal, yes := value.X.(*ast.BasicLit)
			if !yes || value.Op != token.SUB || (literal.Kind != token.INT && literal.Kind != token.FLOAT && literal.Kind != token.IMAG) {
				return nil, false
			}
		default:
			return nil, false
		}
		var out bytes.Buffer
		if format.Node(&out, token.NewFileSet(), arg) != nil {
			return nil, false
		}
		args = append(args, out.String())
	}
	return args, true
}

// validTest 判断测试是否直接断言目标入口。
// [参数] fn：测试声明；wanted：目标入口。
// [返回] 是否可证明。
// 最近修改时间：2026-11-30 检查直接断言。
func validTest(fn *ast.FuncDecl, wanted target) bool {
	if fn.Body == nil || len(fn.Body.List) != 1 || fn.Type.Params == nil || len(fn.Type.Params.List) != 1 || len(fn.Type.Params.List[0].Names) != 1 {
		return false
	}
	arg := wanted.info.Defs[fn.Type.Params.List[0].Names[0]]
	check, ok := fn.Body.List[0].(*ast.IfStmt)
	if !ok || check.Init != nil || check.Else != nil || len(check.Body.List) != 1 {
		return false
	}
	binary, ok := check.Cond.(*ast.BinaryExpr)
	if !ok || (binary.Op != token.NEQ && binary.Op != token.EQL) {
		return false
	}
	if _, ok := call(binary.X, wanted); !ok {
		return false
	}
	if _, ok := binary.Y.(*ast.BasicLit); !ok {
		return false
	}
	stmt, ok := check.Body.List[0].(*ast.ExprStmt)
	if !ok {
		return false
	}
	fail, ok := stmt.X.(*ast.CallExpr)
	if !ok {
		return false
	}
	selector, ok := fail.Fun.(*ast.SelectorExpr)
	if !ok {
		return false
	}
	id, ok := selector.X.(*ast.Ident)
	method, valid := wanted.info.Uses[selector.Sel].(*types.Func)
	return ok && valid && wanted.info.Uses[id] == arg && method.Pkg() != nil && method.Pkg().Path() == "testing" && (method.Name() == "Fatal" || method.Name() == "Fatalf" || method.Name() == "Error" || method.Name() == "Errorf")
}

// validMain 判断样本是否直接输出目标入口。
// [参数] fn：main 声明；wanted：目标入口。
// [返回] 标准化实参与是否可证明。
// 最近修改时间：2026-11-30 检查输出依赖。
func validMain(fn *ast.FuncDecl, wanted target) ([]string, bool) {
	if fn.Body == nil || len(fn.Body.List) != 1 {
		return nil, false
	}
	stmt, ok := fn.Body.List[0].(*ast.ExprStmt)
	if !ok {
		return nil, false
	}
	outer, ok := stmt.X.(*ast.CallExpr)
	if !ok || len(outer.Args) != 1 {
		return nil, false
	}
	selector, ok := outer.Fun.(*ast.SelectorExpr)
	if !ok {
		return nil, false
	}
	id, ok := selector.X.(*ast.Ident)
	if !ok {
		return nil, false
	}
	pkg, ok := wanted.info.Uses[id].(*types.PkgName)
	function, valid := wanted.info.Uses[selector.Sel].(*types.Func)
	if !ok || !valid || pkg.Imported().Path() != "fmt" || function.Pkg() == nil || function.Pkg().Path() != "fmt" || (function.Name() != "Print" && function.Name() != "Println") {
		return nil, false
	}
	return call(outer.Args[0], wanted)
}

// main 读取源码并检查目标函数。
// [参数] 无。
// [返回] 无。
// 最近修改时间：2026-11-30 提供语法证据入口。
func main() {
	path := flag.String("file", "", "Go 文件")
	name := flag.String("function", "", "函数名")
	importPath := flag.String("import", "", "入口所在包")
	entry := flag.String("entry", "", "入口名")
	mode := flag.String("mode", "", "test 或 main")
	category := flag.String("category", "", "测试类别")
	flag.Parse()
	files, err := filepath.Glob(*path)
	if err != nil || len(files) == 0 {
		fmt.Fprintln(os.Stderr, "找不到源码文件")
		os.Exit(1)
	}
	matches := 0
	var args []string
	for _, path := range files {
		fileset := token.NewFileSet()
		f, err := parser.ParseFile(fileset, path, nil, parser.ParseComments)
		if err != nil {
			fmt.Fprintln(os.Stderr, "解析失败")
			os.Exit(1)
		}
		for _, decl := range f.Decls {
			fn, ok := decl.(*ast.FuncDecl)
			if !ok || fn.Name.Name != *name {
				continue
			}
			info, err := checkTypes(fileset, f)
			if err != nil {
				fmt.Fprintln(os.Stderr, "无法确定证据文件类型:", err)
				os.Exit(1)
			}
			wanted := target{path: *importPath, name: *entry, info: info}
			valid := *mode == "test" && validTest(fn, wanted) && validCategory(f, categoryCheck{test: fn, category: *category})
			if *mode == "main" {
				args, valid = validMain(fn, wanted)
			}
			if valid {
				matches++
			} else {
				fmt.Fprintln(os.Stderr, "无法证明入口调用与断言或输出的关系")
				os.Exit(1)
			}
		}
	}
	if matches != 1 {
		fmt.Fprintln(os.Stderr, "函数缺失或不唯一")
		os.Exit(1)
	}
	if *mode == "main" {
		json.NewEncoder(os.Stdout).Encode(args)
	}
}
