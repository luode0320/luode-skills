import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[2] / "micro-function-rules/scripts"
sys.path.insert(0, str(SCRIPTS))
from micro_symbols import SymbolOptions, check_symbols, cleanup_analyzer


class GlobalStateTest(unittest.TestCase):
    def test_mutations_and_read_only_globals(self):
        """验证业务代码的包级状态写入与只读数据区分。

        [参数] self: 测试实例
        [返回] 无
        最近修改时间: 2026-12-01 覆盖单个实现修改共享状态及引用逸出。
        """
        cases = [
            ("const value = 1", "return value", False),
            ("var value = 1", "return value", False),
            ("var value = map[string]int{\"x\": 1}", 'return value["x"]', False),
            ("var value = map[string]int{\"x\": 1}", 'return len(value)', False),
            ("var value int", "value++; return value", True),
            ("var value int", "value = 2; return value", True),
            ("var value int", "for value = range []int{1} {}; return value", True),
            ("var value int", "for _, value = range []int{1} {}; return value", True),
            ("var value int", "for value := range []int{1} { _ = value }; return value", False),
            ("type state struct{ n int }; var value state", "value.n++; return value.n", True),
            ("type state struct{ n int }; var value any = &state{}", "value.(*state).n++; return 0", True),
            ("var value = map[string]int{}", 'value["x"] = 2; return value["x"]', True),
            ("var value int", "p := &value; *p = 2; return value", True),
            ("var value = []int{1}", "p := value; p[0]++; return value[0]", True),
            ("var value = []int{1}", "value[:][0]++; return value[0]", True),
            ("var value = []int{1}", "p := value[:]; p[0]++; return value[0]", True),
            ("var value = []int{1}; func alter(p []int) { p[0]++ }", "alter(value[:]); return value[0]", True),
            ("var value = map[string]*int{\"x\": new(int)}", "for _, p := range value { *p = 2 }; return 0", True),
            ("var value = map[*int]int{new(int): 1}", "for p := range value { *p = 2 }; return 0", True),
            ("var value = map[*int]int{new(int): 1}", "for range value { }; return 0", False),
            ("var value = map[*int]int{new(int): 1}", "for _ = range value { }; return 0", False),
            ("var value = map[string]int{\"x\": 1}", "for key := range value { return len(key) }; return 0", False),
            ("var value int", "value := 1; value++; return value", False),
        ]
        try:
            with tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                (root / "go.mod").write_text("module example.local/state\n\ngo 1.20\n", encoding="utf-8")
                folder = root / "internal/service"
                folder.mkdir(parents=True)
                source = folder / "count.go"
                for declaration, body, expected in cases:
                    with self.subTest(body=body):
                        source.write_text(f"package service\n{declaration}\nfunc Count() int {{ return count_v1() }}\nfunc count_v1() int {{ {body} }}\n", encoding="utf-8")
                        _, errors = check_symbols(root, SymbolOptions([source]))
                        self.assertEqual(any("包级变量" in error for error in errors), expected, errors)
        finally:
            cleanup_analyzer()

    def test_cross_package_writer_invalidates_business_read(self):
        """验证其他生产包写入时，业务代码读取同一状态会被阻断。

        [参数] self: 测试实例
        [返回] 无
        最近修改时间: 2026-12-01 验证跨包符号身份。
        """
        try:
            with tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                (root / "go.mod").write_text("module example.local/state\n\ngo 1.20\n", encoding="utf-8")
                folder = root / "internal/service"
                folder.mkdir(parents=True)
                source = folder / "count.go"
                source.write_text("package service\nvar Value = 1\nfunc Count() int { return count_v1() }\nfunc count_v1() int { return Value }\n", encoding="utf-8")
                writer = root / "internal/writer/update.go"
                writer.parent.mkdir(parents=True)
                writer.write_text('package writer\nimport s "example.local/state/internal/service"\nfunc Update() { s.Value++ }\n', encoding="utf-8")
                _, errors = check_symbols(root, SymbolOptions([source]))
                self.assertTrue(any("包级变量" in error for error in errors), errors)
                writer.write_text('package writer\nimport s "example.local/state/internal/service"\nfunc Read() int { return s.Value }\n', encoding="utf-8")
                _, errors = check_symbols(root, SymbolOptions([source]))
                self.assertFalse(errors, errors)
        finally:
            cleanup_analyzer()

    def test_called_helper_accesses_global_state(self):
        """验证业务函数经帮助函数访问共享状态时仍能发现写入。

        [参数] self: 测试实例
        [返回] 无
        最近修改时间: 2026-12-01 覆盖业务直接调用的帮助函数。
        """
        try:
            with tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                (root / "go.mod").write_text("module example.local/state\n\ngo 1.20\n", encoding="utf-8")
                helper = root / "internal/helper/state.go"
                helper.parent.mkdir(parents=True)
                helper.write_text("package helper\nvar value int\nfunc Next() int { value++; return value }\n", encoding="utf-8")
                source = root / "internal/service/count.go"
                source.parent.mkdir(parents=True)
                source.write_text('package service\nimport "example.local/state/internal/helper"\nfunc Count() int { return count_v1() }\nfunc count_v1() int { return helper.Next() }\n', encoding="utf-8")
                _, errors = check_symbols(root, SymbolOptions([source]))
                self.assertTrue(any("包级变量" in error for error in errors), errors)
                helper.write_text("package helper\nvar value = 1\nfunc Next() int { return value }\n", encoding="utf-8")
                _, errors = check_symbols(root, SymbolOptions([source]))
                self.assertFalse(errors, errors)
        finally:
            cleanup_analyzer()


    def test_read_only_library_calls_are_not_writes(self):
        """验证只读标准库调用不再被判为包级状态写入，真实写入仍阻断。

        [参数] self: 测试实例
        [返回] 无
        最近修改时间: 2026-12-08 区分只读白名单与真实写入。
        """
        cases = [
            ("fmt", 'var value = []string{"a"}', "", "fmt.Println(value); return 0", False),
            ("fmt", 'var value = []string{"a"}', "", 'return len(fmt.Sprintf("%v", value))', False),
            ("strings", 'var value = []string{"a"}', "", 'return len(strings.Join(value, ","))', False),
            ("log", 'var value = []string{"a"}', "", "log.Print(value); return 0", False),
            ("encoding/json", 'var value = map[string]int{"x": 1}', "", "_, _ = json.Marshal(value); return 0", False),
            ("sort", "var value = []int{1}", "", "sort.Ints(value); return value[0]", True),
            ("", "var value = []int{1}", "func alter(p []int) { p[0]++ }", "alter(value); return value[0]", True),
            ("encoding/json", "var value = []int{}", "", '_ = json.Unmarshal([]byte("[]"), &value); return 0', True),
        ]
        try:
            with tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                (root / "go.mod").write_text("module example.local/ro\n\ngo 1.20\n", encoding="utf-8")
                folder = root / "internal/service"
                folder.mkdir(parents=True)
                source = folder / "count.go"
                for pkg, declaration, extra, body, expected in cases:
                    with self.subTest(body=body):
                        imports = 'import "%s"\n' % pkg if pkg else ""
                        source.write_text(
                            "package service\n%s%s\n%s\n"
                            "func Count() int { return count_v1() }\n"
                            "func count_v1() int { %s }\n" % (imports, declaration, extra, body),
                            encoding="utf-8",
                        )
                        _, errors = check_symbols(root, SymbolOptions([source]))
                        self.assertEqual(any("包级变量" in error for error in errors), expected, errors)
        finally:
            cleanup_analyzer()


if __name__ == "__main__":
    unittest.main()
