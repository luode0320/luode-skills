package main

import (
	"fmt"
	"go/ast"
	"go/parser"
	"go/token"
	"go/types"
)

type fileDeclaration struct {
	Name     string   `json:"name"`
	Receiver string   `json:"receiver"`
	Tokens   []string `json:"tokens"`
	Forward  string   `json:"forward"`
}

// fileDeclarations 从单个 Go 源文件提取函数声明和版本比较词法序列。
// [参数] path：Go 源文件路径。
// [返回] 函数声明列表和解析错误。
// 最近修改时间：2026-11-30 新增历史基线解析入口。
func fileDeclarations(path string) ([]fileDeclaration, error) {
	files := token.NewFileSet()
	file, err := parser.ParseFile(files, path, nil, parser.ParseComments|parser.SkipObjectResolution)
	if err != nil {
		return nil, err
	}
	result := []fileDeclaration{}
	for _, node := range file.Decls {
		fn, ok := node.(*ast.FuncDecl)
		if !ok {
			continue
		}
		receiver := ""
		if fn.Recv != nil && len(fn.Recv.List) > 0 {
			receiver = types.ExprString(fn.Recv.List[0].Type)
		}
		tokens := declarationTokens(files, fn)
		if tokens == nil {
			return nil, fmt.Errorf("无法提取函数 %s 的词法序列", fn.Name.Name)
		}
		result = append(result, fileDeclaration{Name: fn.Name.Name, Receiver: receiver, Tokens: tokens, Forward: syntaxForward(fn)})
	}
	return result, nil
}

// syntaxForward 提取单语句转发目标名称。
// [参数] fn：函数语法声明。
// [返回] 目标函数名称，非转发则为空。
// 最近修改时间：2026-11-30 对比历史入口转发。
func syntaxForward(fn *ast.FuncDecl) string {
	if fn.Body == nil || len(fn.Body.List) != 1 {
		return ""
	}
	var expression ast.Expr
	switch statement := fn.Body.List[0].(type) {
	case *ast.ReturnStmt:
		if len(statement.Results) == 1 {
			expression = statement.Results[0]
		}
	case *ast.ExprStmt:
		expression = statement.X
	}
	call, ok := expression.(*ast.CallExpr)
	if !ok {
		return ""
	}
	switch target := call.Fun.(type) {
	case *ast.Ident:
		return target.Name
	case *ast.SelectorExpr:
		return target.Sel.Name
	}
	return ""
}
