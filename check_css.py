css = open('static/css/kaze-app.css', encoding='utf-8').read()
stack = []
for i, char in enumerate(css):
    if char == '{':
        stack.append(i)
    elif char == '}':
        if stack: stack.pop()
        else: print(f"Extra closing brace at index {i}")
if stack:
    print(f"Missing closing braces for blocks starting at: {stack}")
    for idx in stack:
        print(f"Context around index {idx}:")
        print(css[max(0, idx-100):idx+100])
