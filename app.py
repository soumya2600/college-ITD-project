import ast
import operator
from flask import Flask, render_template_string, request

app = Flask(__name__)

# Safe math operators
OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.USub: operator.neg,
}

def safe_eval(expr):
    """Safely evaluate basic arithmetic expressions."""
    def _eval(node):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        elif isinstance(node, ast.BinOp) and type(node.op) in OPERATORS:
            return OPERATORS[type(node.op)](_eval(node.left), _eval(node.right))
        elif isinstance(node, ast.UnaryOp) and type(node.op) in OPERATORS:
            return OPERATORS[type(node.op)](_eval(node.operand))
        raise ValueError("Unsupported operation")

    tree = ast.parse(expr, mode='eval')
    return _eval(tree.body)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Flask Calculator</title>
    <style>
        body { font-family: sans-serif; display: flex; justify-content: center; margin-top: 50px; background: #f4f4f5; }
        .calc { background: #222; padding: 20px; border-radius: 10px; width: 260px; box-shadow: 0 4px 10px rgba(0,0,0,0.2); }
        input { width: 100%; height: 50px; font-size: 1.5em; text-align: right; margin-bottom: 15px; padding: 5px; box-sizing: border-box; border: none; border-radius: 5px; }
        .grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; }
        button { padding: 15px; font-size: 1.2em; border: none; border-radius: 5px; cursor: pointer; background: #444; color: white; }
        button:hover { background: #555; }
        .op { background: #f39c12; }
        .op:hover { background: #e67e22; }
        .eq { background: #27ae60; grid-column: span 2; }
        .eq:hover { background: #2ecc71; }
        .clr { background: #c0392b; grid-column: span 2; }
        .clr:hover { background: #e74c3c; }
    </style>
</head>
<body>
    <div class="calc">
        <form method="POST">
            <input type="text" name="expression" id="display" value="{{ result }}" readonly>
            <div class="grid">
                <button type="button" class="clr" onclick="clearDisplay()">C</button>
                <button type="button" class="op" onclick="append('/')">÷</button>
                <button type="button" class="op" onclick="append('*')">×</button>

                <button type="button" onclick="append('7')">7</button>
                <button type="button" onclick="append('8')">8</button>
                <button type="button" onclick="append('9')">9</button>
                <button type="button" class="op" onclick="append('-')">−</button>

                <button type="button" onclick="append('4')">4</button>
                <button type="button" onclick="append('5')">5</button>
                <button type="button" onclick="append('6')">6</button>
                <button type="button" class="op" onclick="append('+')">+</button>

                <button type="button" onclick="append('1')">1</button>
                <button type="button" onclick="append('2')">2</button>
                <button type="button" onclick="append('3')">3</button>
                <button type="button" onclick="append('.')">.</button>

                <button type="button" onclick="append('0')">0</button>
                <button type="submit" class="eq">=</button>
            </div>
        </form>
    </div>

    <script>
        const display = document.getElementById('display');
        function append(val) {
            if (display.value === 'Error') display.value = '';
            display.value += val;
        }
        function clearDisplay() {
            display.value = '';
        }
    </script>
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def index():
    result = ""
    if request.method == "POST":
        expr = request.form.get("expression", "")
        try:
            res = safe_eval(expr)
            # Format cleanly (remove trailing .0 for whole numbers)
            result = int(res) if res == int(res) else round(res, 6)
        except Exception:
            result = "Error"
    return render_template_string(HTML_TEMPLATE, result=result)

if __name__ == "__main__":
    app.run(debug=True)
