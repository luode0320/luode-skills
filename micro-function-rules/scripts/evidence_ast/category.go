package main

import (
	"go/ast"
	"go/types"
	"strings"
)

type target struct {
	path, name string
	info       *types.Info
}

type categoryCheck struct {
	test     *ast.FuncDecl
	category string
}

// validCategory 检查测试自身注释中的用例类别。
// [参数] file：Go 文件；check：测试声明及类别。
// [返回] 类别是否唯一匹配。
// 最近修改时间：2026-11-30 防止跨测试借用类别标记。
func validCategory(file *ast.File, check categoryCheck) bool {
	test, category := check.test, check.category
	if category != "主路径" && category != "边界" && category != "异常" {
		return false
	}
	text := ""
	if test.Doc != nil {
		text += test.Doc.Text()
	}
	for _, group := range file.Comments {
		if test.Body != nil && group.Pos() >= test.Body.Pos() && group.End() <= test.Body.End() {
			text += group.Text()
		}
	}
	for _, name := range []string{"主路径", "边界", "异常"} {
		found := strings.Contains(text, "["+name+"]")
		if found != (name == category) {
			return false
		}
	}
	return true
}
