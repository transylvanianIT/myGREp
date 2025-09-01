import sys
from csv import excel


def tokenize(pattern):
    tokens = []
    i = 0
    while i < len(pattern):
        if pattern[i] == "\\":
            tokens.append(pattern[i:i+2])
            i += 2
        elif pattern[i] == "[":
            j = i
            while  pattern[j] != "]":
                j += 1
            tokens.append(pattern[i:j+1])
            i = j+1
        elif pattern[i] == "()|":
            tokens.append(pattern[i])
            i +=1
        else:
            if i+1 < len(pattern) and pattern[i+1] in ["+", "?", "*"]:
                tokens.append(pattern[i] + pattern[i+1])
                i = i+2
            else:
                tokens.append(pattern[i])
                i += 1
    return tokens

def match_tokens(ch, token):
    if token == r"\d":
        return ch.isdigit()
    elif token == r"\w":
        return ch.isalnum() or ch == "_"
    elif token == ".":
        return True
    elif token.startswith("[^") and token.endswith("]"):
        excluded = token[2:-1]
        return ch not in excluded
    elif token.startswith("[") and token.endswith("]"):
        allowed = token[1:-1]
        return ch in allowed
    else:
        return ch == token

def match_pattern(input_line, tokens):
    i = 0
    j = 0
    while i < len(tokens):
        token = tokens[i]

        if token == "(":
            matched, new_i = match_group(input_line[j:], tokens, i)
            if not matched:
                return False
            j += len(input_line[j:])
            i = new_i


        elif token.endswith("+"):
            base = token[:-1]
            count = 0
            while j < len(input_line) and match_tokens(input_line[j], base):
                count += 1
                j += 1
            if count == 0:
                return False
            i += 1

        elif token.endswith("?"):
            base = token[:-1]
            if j < len(input_line) and match_tokens(input_line[j], base):
                j += 1
            i += 1
        else:
            if j >= len(input_line) or not match_tokens(input_line[j], token):
                return False
            i += 1
            j += 1

    return j == len(input_line)

def match_pattern_anywhere(input_line, tokens):
    # încercăm să potrivim pattern-ul la fiecare index posibil
    for start in range(len(input_line) + 1):
        if match_pattern(input_line[start:start+len(tokens)], tokens):
            return True
    return False

def match_group(input_line, tokens, start):
    depth = 0
    i = start
    while i < len(tokens):
        if tokens[i] == "(":
            depth += 1
        elif tokens[i] == ")":
            depth -= 1
            if depth == 0:
                break
        i += 1
    end = i

    group_tokens = tokens[start+1:end]

    try:
        sep = group_tokens.index("|")
        left = group_tokens[:sep]
        right = group_tokens[sep+1:]
    except ValueError:
        left = group_tokens
        right = []

    if match_pattern(input_line, left):
        return True, end+1

    if right and match_pattern(input_line, right):
        return True, end+1

    return False, end+1


def main():
    pattern = sys.argv[2]
    input_line = sys.stdin.read()

    if len(sys.argv) < 3 or sys.argv[1] != "-E":
        print("Expected first argument to be '-E'")
        exit(1)

    tokens = tokenize(pattern)

    match_start = False
    match_end = False

    if tokens and tokens[0] == "^":
        match_start = True
        tokens = tokens[1:]
    if tokens and tokens[-1] == "$":
        match_end = True
        tokens = tokens[:-1]

    match = False
    if match_start and match_end:
        match = match_pattern(input_line, tokens)
    elif match_start:
        match = match_pattern(input_line, tokens)
    elif match_end:
        start = len(input_line) - len(tokens)
        match = start >= 0 and match_pattern(input_line[start:], tokens)
    else:
        match = match_pattern_anywhere(input_line, tokens)

    exit(0 if match else 1)

if __name__ == "__main__":
    main()
