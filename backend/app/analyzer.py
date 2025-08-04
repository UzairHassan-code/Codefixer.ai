# D:\codefixer.ai\backend\app\analyzer.py
import ast
from app.llm_helper import get_llm_response
from app.langchain_pipeline import gemini_chain, fix_verifier_chain


class BugDetector(ast.NodeVisitor):
    def __init__(self):
        self.issues = []
        self.current_function = None
        self.assigned_vars = set()
        self.used_vars = set()
        self.nesting_depth = 0

    def visit_While(self, node):
        if isinstance(node.test, ast.Constant) and node.test.value == True:
            self.issues.append({
                "line": node.lineno,
                "issue": "Possible infinite loop detected.",
                "suggestion": "Add a break condition or timeout."
            })
        self.generic_visit(node)

    def visit_FunctionDef(self, node):
        self.current_function = node.name
        self.assigned_vars = set()
        self.used_vars = set()

        has_return = any(isinstance(n, ast.Return) for n in ast.walk(node))
        if not has_return:
            self.issues.append({
                "line": node.lineno,
                "issue": f"Function '{node.name}' may be missing a return statement.",
                "suggestion": "Consider returning a value or None explicitly."
            })
        self.generic_visit(node)

                # Check unused variables
        unused = self.assigned_vars - self.used_vars
        for var in unused:
            self.issues.append({
                "line": node.lineno,
                "issue": f"Variable '{var}' is assigned but never used.",
                "suggestion": "Remove or use the variable to clean up the code."
            })
    def visit_Assign(self, node):
        if isinstance(node.targets[0], ast.Name):
            self.assigned_vars.add(node.targets[0].id)
        self.generic_visit(node)

    def visit_Name(self, node):
        if isinstance(node.ctx, ast.Load):  # variable is being used
            self.used_vars.add(node.id)
        self.generic_visit(node)

    def visit_If(self, node):
        self.nesting_depth += 1
        if self.nesting_depth > 3:
            self.issues.append({
                "line": node.lineno,
                "issue": f"Code is nested more than 3 levels deep.",
                "suggestion": "Consider simplifying or refactoring logic."
            })
        self.generic_visit(node)
        self.nesting_depth -= 1

    def visit_Call(self, node):
        # Detect self-recursion
        if isinstance(node.func, ast.Name) and node.func.id == self.current_function:
            self.issues.append({
                "line": node.lineno,
                "issue": f"Function '{self.current_function}' is calling itself — possible recursion.",
                "suggestion": "Ensure there's a base case to prevent infinite recursion."
            })
        self.generic_visit(node)

def analyze_code(code: str):
    try:
        tree = ast.parse(code)
        detector = BugDetector()
        detector.visit(tree)

        lines=code.split('\n')

        for issue in detector.issues:
            line_num=issue["line"]
            snippet=lines[line_num-1] if 0<line_num<= len(lines) else ""
            llm_output=gemini_chain.invoke({"code": snippet, "issue": issue["issue"]})
            issue["llm_advice"]=llm_output

            # Add verification
            verification = fix_verifier_chain.invoke({
            "code": snippet,
            "issue": issue["issue"],
            "fix": llm_output
            })
            issue["verification"] = verification
        return detector.issues
    except Exception as e:
        return [{"line": 0, "issue": "Parsing error", "suggestion": str(e)}]
