css = open('static/css/kaze-app.css', encoding='utf-8').read()

opens = css.count('{')
closes = css.count('}')
print(f"Total '{{': {opens}, Total '}}': {closes}, Difference: {opens - closes}")
print()

stack = []
unmatched_close = []
for i, c in enumerate(css):
    if c == '{':
        stack.append(i)
    elif c == '}':
        if stack:
            stack.pop()
        else:
            unmatched_close.append(i)

print(f"=== Unmatched OPEN braces: {len(stack)} ===")
for pos in stack:
    print(f"\n--- Unclosed '{{' at offset {pos} ---")
    start = max(0, pos - 150)
    end = min(len(css), pos + 400)
    print(css[start:end])
    print("---")

if unmatched_close:
    print(f"\n=== Unmatched CLOSE braces: {len(unmatched_close)} ===")
    for pos in unmatched_close:
        print(f"Extra '}}' at offset {pos}, context: {css[max(0,pos-60):pos+30]!r}")