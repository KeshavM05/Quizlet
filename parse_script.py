import json

def parse():
    with open('d:\\Programming\\Quizlet\\newquestions.md', 'r', encoding='utf-8') as f:
        lines = [line.strip() for line in f.read().split('\n')]
    
    # split into top and bottom
    split_idx = 0
    for i, line in enumerate(lines):
        if line == "these are the actual answers to questions.":
            split_idx = i
            break
            
    top_lines = lines[:split_idx]
    bottom_lines = lines[split_idx:]
    
    # parse top into dictionary mapping Question -> Answer
    correct_answers = {}
    i = 0
    while i < len(top_lines):
        if not top_lines[i] or top_lines[i].startswith(str(i) + ":"): # skip empty and numbers
            i += 1
            continue
        q = top_lines[i]
        i += 1
        ans_lines = []
        while i < len(top_lines) and top_lines[i]:
            ans_lines.append(top_lines[i])
            i += 1
        correct_answers[q] = "\n".join(ans_lines)

    # parse bottom
    blocks = []
    current_block = []
    for line in bottom_lines:
        if line == "Definition" or line == "Term" or line == "Choose an answer" or "of 107" in line or line == "Don't know?":
            if current_block and line in ("Definition", "Term"):
                blocks.append(current_block)
                current_block = [line]
            else:
                current_block.append(line)
        else:
            if current_block is not None:
                current_block.append(line)
    if current_block:
        blocks.append(current_block)
        
    questions = []
    
    for b in blocks:
        if "Choose an answer" not in b:
            continue
        idx = b.index("Choose an answer")
        
        q_lines = []
        # Question text is between Term/Definition and "Choose an answer"
        start = 1
        while start < idx and not b[start]:
            start += 1
        for j in range(start, idx):
            if b[j]:
                q_lines.append(b[j])
        q_text = "\n".join(q_lines)
        
        opt_start = idx + 1
        options = []
        for j in range(opt_start, len(b)):
            if b[j] == "Don't know?":
                break
            if b[j] and not "of 107" in b[j]:
                options.append(b[j])
                
        # find answer
        ans = correct_answers.get(q_text, "")
        if not ans:
            for k, v in correct_answers.items():
                if v == q_text:
                    ans = k
                    break
            
        if not ans:
            for k, v in correct_answers.items():
                if k.lower() == q_text.lower() or v.lower() == q_text.lower():
                    ans = v if k.lower() == q_text.lower() else k
                    break
                    
        # if the answer is multiple lines, use the first line, or make it a single string.
        # usually options are single line. Let's see if our calculated answer exactly matches one of the options.
        best_opt = ans
        for o in options:
            if o == ans or o.replace('\n', ' ') == ans:
                best_opt = o
                break
        
        # fallback: find overlapping content
        if best_opt not in options:
            for o in options:
                if ans in o or o in ans:
                    best_opt = o
                    break
                    
        if not best_opt and options:
            # Maybe the answer in top_lines is slightly different
            pass

        questions.append({
            "q": q_text,
            "a": best_opt,
            "options": options
        })
        
    print(f"Parsed {len(questions)} questions")
    
    # generate JS string
    js_out = ""
    for q in questions:
        q_str = json.dumps(q["q"])
        a_str = json.dumps(q["a"])
        opt_str = json.dumps(q["options"])
        js_out += f"        {{ q: {q_str}, a: {a_str}, options: {opt_str} }},\n"
        
    with open('d:\\Programming\\Quizlet\\parsed_questions.js', 'w', encoding='utf-8') as f:
        f.write(js_out)

if __name__ == '__main__':
    parse()
