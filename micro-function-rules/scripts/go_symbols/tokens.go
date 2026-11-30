package main

import (
	"bytes"
	"go/ast"
	"go/format"
	"go/scanner"
	"go/token"
)

// declarationTokens 获取函数声明的格式无关词法序列。
// [参数] files：源码位置表；fn：函数声明。
// [返回] 包含关键字、符号与字面量的词法序列。
// 最近修改时间：2026-11-30 新增函数版本对比数据。
func declarationTokens(files *token.FileSet, fn *ast.FuncDecl) []string {
	copyFn := *fn
	copyFn.Doc = nil
	var buf bytes.Buffer
	if err := format.Node(&buf, files, &copyFn); err != nil {
		return nil
	}
	positions := token.NewFileSet()
	f := positions.AddFile("declaration.go", positions.Base(), buf.Len())
	var s scanner.Scanner
	s.Init(f, buf.Bytes(), nil, 0)
	result := []string{}
	for {
		_, tok, literal := s.Scan()
		if tok == token.EOF {
			return result
		}
		if tok == token.COMMENT || (tok == token.SEMICOLON && literal == "\n") {
			continue
		}
		result = append(result, tok.String()+":"+literal)
	}
}
