import ast
import os
from pydantic.alias_generators import to_camel

PY_TO_TS_TYPE_MAP = {
    "int": "number",
    "float": "number",
    "Decimal": "string",
    "str": "string",
    "EmailStr": "string",
    "bool": "boolean",
    "datetime": "string",
    "DatetimeOptional": "string | null",
    "date": "string",
    "UUID": "string",
}

def parse_annotation(annotation) -> str:
    if isinstance(annotation, ast.Subscript):
        # Detects things like Dict[], dict[], tuple[], ...
        root = annotation.value.id.lower() if isinstance(annotation.value, ast.Name) else ""
        arg = annotation.slice

        if root == "optional":
            return f"{parse_annotation(arg)} | null"
        
        if root == "list":
            return f"{parse_annotation(arg)}[]"
        
        if root == "literal":
            return "string"
        
        if root == "union":
            if isinstance(arg, ast.Tuple):
                return " | ".join(parse_annotation(e) for e in arg.elts)
            return parse_annotation(arg)
        
        if root in ["dict", "dictstr", "dict[str"]:
            if isinstance(arg, ast.Tuple) and len(arg.elts) == 2:
                key_type = parse_annotation(arg.elts[0])
                value_type = parse_annotation(arg.elts[1])
            else:
                key_type = "string"
                value_type = parse_annotation(arg)
            return f"Record<{key_type}, {value_type}>"

    elif isinstance(annotation, (ast.BinOp, ast.BitOr)):
        # Python syntax of "str | int | bool"
        return f"{parse_annotation(annotation.left)} | {parse_annotation(annotation.right)}"
    
    elif isinstance(annotation, ast.Name):
        # Checks for names like int, bool, Post, UUID
        return PY_TO_TS_TYPE_MAP.get(annotation.id, annotation.id)
    
    elif isinstance(annotation, ast.Attribute):
        # Checks for something like datetime.datetime
        return annotation.attr
    
    elif isinstance(annotation, ast.Constant):
        # Checks for something like: Literal["Apple", "Banana"]
        return str(annotation.value)
    
    return "any"


def extract_models(source_code: str):
    tree = ast.parse(source_code)
    ts_output = ""

    for node in tree.body:
        if isinstance(node, ast.ClassDef):
            # class User(BaseSchema)
            bases = [b.id for b in node.bases if isinstance(b, ast.Name)]
            if "BaseSchema" not in bases:
                continue

            model_name = node.name
            fields = []
            for stmt in node.body:
                if isinstance(stmt, ast.AnnAssign) and isinstance(
                    stmt.target, ast.Name
                ):
                    field_name = to_camel(stmt.target.id)
                    field_type = parse_annotation(stmt.annotation)
                    fields.append((field_name, field_type))

            # Generate TypeScript interface
            ts_output += f"export interface {model_name} {{\n"
            for name, ts_type in fields:
                ts_output += f"  {name}: {ts_type};\n"
            ts_output += "};\n\n"

    return ts_output


if __name__ == "__main__":
    files = [
        ("request.py", "request.ts"),
        ("response.py", "response.ts"),
    ]

    for file in files:
        in_file = os.path.join("api/schemas", file[0])
        out_file = os.path.join("ui/lib/types", file[1])

        with open(in_file, "r") as f:
            source = f.read()

        ts_output = extract_models(source)

        with open(out_file, "w+") as f:
            f.write(ts_output)
        print(f"✅✅✅ TypeScript types written to {out_file}")
