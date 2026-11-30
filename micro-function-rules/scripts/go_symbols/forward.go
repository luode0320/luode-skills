package main

import (
	"go/ast"
	"go/types"
)

// forwardTarget 确认入口只调用一个实现，并原序传递参数和值。
// [参数] fn：Go 函数声明；info：类型绑定信息。
// [返回] 直接转发的函数对象，其他函数返回空。
// 最近修改时间：2026-11-26 区分纯转发和带业务语句的入口。
func forwardTarget(fn *ast.FuncDecl, info *types.Info) *types.Func {
	if fn.Body == nil || len(fn.Body.List) != 1 {
		return nil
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
		return nil
	}
	entry, ok := info.Defs[fn.Name].(*types.Func)
	if !ok {
		return nil
	}
	signature := entry.Signature()
	parameters := signature.Params()
	if len(call.Args) != parameters.Len() || call.Ellipsis.IsValid() != signature.Variadic() {
		return nil
	}
	for index, argument := range call.Args {
		name, ok := argument.(*ast.Ident)
		if !ok || info.Uses[name] != parameters.At(index) {
			return nil
		}
	}
	var target *ast.Ident
	switch function := call.Fun.(type) {
	case *ast.Ident:
		target = function
	case *ast.SelectorExpr:
		receiver, ok := function.X.(*ast.Ident)
		if !ok || signature.Recv() == nil || info.Uses[receiver] != signature.Recv() {
			return nil
		}
		target = function.Sel
	}
	forwarded, _ := info.Uses[target].(*types.Func)
	return forwarded
}
