"""Models that never end. A loop that runs on can fill the memory of the drawing service and take the whole service down with
it, for every photo that is drawn there. So the first drawing of a module is asked with a count in its loops: past the limit
it throws, an ordinary error of the module. The picture is the same, and the module that ships never holds the count. It
counts rounds, not time, so a run and its replay decide alike.

A plain `for (i = a; i < n; i++)` is asked once, at its start, whether it has an end within STEPS rounds (not when its end or its
step calls a function: that would be one call more than the module makes, and a row of chance numbers would run on from another
place). A `while`, a `do` and any other `for` may take ROUNDS rounds each time it is entered, MAKING when each round makes something.
What is kept from that moment on, by it and by all it calls, may not pass ADDED: it is counted by its size, in steps of eight bytes
(a number 1, a list its entries, an object its fields, a shape its points, a part put into the scene 640), and the limit is about
a third of the 256 MB a module has for itself. So a loop that runs on is stopped before the memory is full, and one that only looks
something up or paints is left alone. No list may grow beyond LENGTH or be made with more than SIZE places. A function that calls
itself without an end needs no count: the engine stops it with an ordinary error."""
from __future__ import annotations

import re

from .codefix import _partners
from .powfix import _tokens

ROUNDS = 4_000_000  # of a loop that makes nothing: it can take time, not memory
MAKING = 700_000  # of a loop that makes lists or objects in each round
ADDED = 10_000_000  # steps of eight bytes
STEPS = 40_000_000
LENGTH = 4_000_000
SIZE = 100_000_000
_WORD = re.compile(r"[A-Za-z_$][\w$]*")
_SET = r"(?:(?:\*\*|>>>|<<|>>|&&|\|\||\?\?|[-+*/%&|^])?=(?!=)|\+\+|--)"
_HEAD = ('let __p=0;const __end=(t)=>{{throw new Error(t)}},'
         '__go=()=>__end("a loop runs on without an end"),'
         '__reach=(a,b,s,up)=>{{if((up?b>a:b<a)&&!((b-a)/s<{steps}&&(b-a)/s>=0))__end("a loop has no end it can reach");return 0}},'
         '__heavy=(o)=>{{if(typeof o!=="object"||o===null)return 1;if(o.isObject3D)return 200;if(o.length>=0)return 22+o.length*(typeof o[0]==="object"?14:1);'
         'if(o.curves)return 100+30*o.curves.length;let n=6;for(const k in o){{const v=o[k];n+=typeof v==="object"&&v!==null?v.length>0?8+v.length:14:2}}return n}},'
         '__kept=(o,n)=>{{__p+=typeof o==="number"?n:n*__heavy(o);return o}},'
         '__len=(a)=>a?a.length:0,__grown=(n,k,a)=>{{if(k>n)__p+=(k-n)*__heavy(a[k-1]);if(k>{length})__end("a list grows without an end");return k}},'
         '__made=(o)=>{{if(o){{const a=o.attributes;if(a)__p+=250+(a.position?a.position.count*6:0);else if(o.isObject3D)__p+=640;else if(o.curves)__p+=30;else if(o instanceof Set)__p+=6}}return o}},'
         '__long=(k)=>{{if(k>{length})__end("a list grows without an end");return k}},'
         '__list=(a)=>{{__p+=a.length;if(a.length>{length})__end("a list grows without an end");return a}},'
         '__size=(k,u)=>{{const n=typeof k==="number"?k:k&&k.length;if(n>99)__p+=n*(u||.4);if(n>{size})__end("a list is too long");return k}};')
_DRAWN = frozenset(("lineTo", "quadraticCurveTo", "bezierCurveTo", "splineThru", "arc", "absarc", "ellipse", "absellipse"))
_NUMBER = re.compile(r"(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")
_VALUE_BEFORE = frozenset(("return", "typeof", "case", "in", "of", "new", "delete", "void", "yield", "else", "do", "await"))


def _line(text: str) -> str:
    """A line break behind a text that may end in a note; else none, so that the lines of the module keep their numbers."""
    return "\n" if "//" in text else ""


class _Reader:
    def __init__(self, source: str) -> None:
        self.source = source
        self.toks = _tokens(source)
        self.partner = _partners(source, self.toks) if self.toks is not None else None
        self.T = [source[a:b] for _, a, b in self.toks] if self.partner is not None else []
        self.put: list[tuple[int, int, tuple[int, int, int], str]] = []  # from, to, order at one place, text

    def word(self, at: int, *names: str) -> bool:
        """Whether the token is one of these words, not a property of something."""
        return 0 <= at < len(self.T) and self.toks[at][0] == "word" and self.T[at] in names and (not at or self.T[at - 1] not in (".", "?."))

    def text(self, start: int, end: int) -> str:
        """The source of the tokens from start up to end, end not included."""
        return self.source[self.toks[start][1]:self.toks[end - 1][2]] if end > start else ""

    def inside(self, start: int, end: int, sign: str) -> list[int]:
        """The places of a sign between two tokens, outside all brackets."""
        found, at = [], start
        while at < end:
            if self.partner.get(at, -1) > at:
                at = self.partner[at] + 1
                continue
            if self.T[at] == sign:
                found.append(at)
            at += 1
        return found

    def before(self, at: int, text: str) -> None:
        self.put.append((self.toks[at][1], self.toks[at][1], (1, 0, len(self.put)), text))

    def after(self, at: int, text: str) -> None:
        self.put.append((self.toks[at][2], self.toks[at][2], (0, 0, len(self.put)), text))

    def around(self, first: int, last: int, opened: str, closed: str = ")") -> None:
        """A call put around the tokens first to last. Where several begin or end at one place, the wider one stands outside; of two
        around the same tokens the one that was put first."""
        start, end = self.toks[first][1], self.toks[last][2]
        self.put += [(start, start, (1, -end, len(self.put)), opened), (end, end, (0, -start, -len(self.put)), closed)]

    def instead(self, first: int, last: int, text: str) -> None:
        self.put.append((self.toks[first][1], self.toks[last][2], (2, 0, 0), text))

    def chain(self, at: int) -> int | None:
        """The first token of `a.b[c](d)` that ends at a token; None when it isn't a plain chain."""
        while at >= 0:
            if self.T[at] in (")", "]"):
                at = self.partner[at]
                if at and self.T[at - 1] == ")" and self.word(self.partner[at - 1] - 1, "if", "for", "while", "with"):
                    return at  # the head of a loop stands before it
                if at and (self.T[at - 1] in (")", "]") or self.toks[at - 1][0] == "word" and self.T[at - 1] not in _VALUE_BEFORE):
                    at -= 1
                    continue
                return at
            if self.toks[at][0] != "word":
                return None
            if at and self.T[at - 1] == ".":
                at -= 2
                continue
            return None if at and self.T[at - 1] in ("?.", "new") else at
        return None

    def entry(self, close: int) -> bool:
        """Whether a `]` closes the place of an entry, as in `a[i]`, not a list."""
        at = self.partner[close]
        return at > 0 and (self.T[at - 1] in (")", "]") or self.toks[at - 1][0] == "word" and self.T[at - 1] not in _VALUE_BEFORE and self.T[at - 1] not in ("let", "const", "var"))

    def weigh(self, start: int, end: int) -> bool:
        """What a list is given, between two brackets: the first of the values stands for all that are written out. False when a list
        is spread there: that isn't touched, for the engine's error names it."""
        cuts = [start - 1, *self.inside(start, end, ","), end]
        parts = [(a + 1, b) for a, b in zip(cuts, cuts[1:]) if b > a + 1]
        if any(self.T[a] == "..." for a, _ in parts):
            return False
        if parts:
            self.around(parts[0][0], parts[0][1] - 1, "__kept(", f",{len(parts)})")
        return True

    def pattern(self, at: int) -> bool:
        """Whether a bracket stands among the parameters of a function, or in a pattern that is set."""
        around = [k for k in range(at) if self.partner.get(k, -1) > at]
        for opened in reversed(around):
            behind = self.T[self.partner[opened] + 1:self.partner[opened] + 2]
            if self.T[opened] == "(":
                return behind == ["=>"] or behind == ["{"] and not self.word(opened - 1, "if", "for", "while", "switch", "with")
            if self.T[opened] == "{" and (opened == 0 or self.T[opened - 1] in (")", "=>", "{", "}", ";", "else", "do", "try")):
                return False
            if behind in (["="], ["of"], ["in"]):
                return True
        return False

    def acts(self, start: int, end: int, sets: bool = False) -> bool:
        """Whether asking for a value once more could change the model, as `rnd()` does: it calls something other than the plain
        functions of Math, or makes or counts something. With `sets` counting is left out: whether it calls or makes something."""
        for at in range(start, end):
            if sets and self.T[at] == "(" and self.word(at - 1, "if", "for", "while", "switch", "return", "typeof", "case", "in", "of", "else"):
                continue
            if sets and self.T[at] == "{":
                if self.T[at - 1] in (")", "else", "{", "}", ";", "do"):
                    continue
                return True
            if self.T[at] == "(" and at > start and (self.toks[at - 1][0] == "word" or self.T[at - 1] in (")", "]", "?.")):
                if self.T[at - 3:at - 1] != ["Math", "."] or self.T[at - 1] == "random" or at - 3 < start:
                    return True
            if self.T[at] in ("new", "delete", "function", "yield", "await", "=>", "{") or self.toks[at][0] not in ("word", "num", "p", *("str",) * sets) or not sets and re.fullmatch(_SET, self.T[at]):
                return True
        return False

    def changed(self, words: list[str], start: int, end: int, listed: str = "", own: str = "") -> bool:
        """Whether one of the names is set, or a list of that name made longer, between two tokens. In a loop up to the length of
        `listed` an entry at the loop's own place is there already: setting it changes no length."""
        body = " ".join(self.T[start:end])
        if listed:
            body = re.sub(rf"(?<![\w$])(?<!\. ){re.escape(listed)} \[ {re.escape(own)} \] ", "_ ", body)
        for name in {word for word in words if _WORD.fullmatch(word)}:
            one = re.escape(name)
            if re.search(rf"(?<![\w$])(?<!\. ){one}(?: \. [\w$]+| \[ [^\]]*\])* (?:{_SET}|\. (?:push|unshift|splice)\b)|(?:\+\+|--) {one}(?![\w$])", body):
                return True
        return False


def _end(r: _Reader, start: int) -> int:
    """The token that closes the body of a loop which begins at a token."""
    return r.partner[start] if start < len(r.T) and r.T[start] == "{" else next(iter(r.inside(start, len(r.T), ";")), len(r.T))


def _go(r: _Reader, count: str, kept: str, start: int, end: int, most: int, added: int) -> str:
    """The count of a round, written into the loop itself, for a call would slow a tight loop down. What is kept needs asking
    only where the loop, from its head to the end of its body, calls something."""
    if r.acts(start, end, sets=True):
        return f"(++{count}>{most}||__p-{kept}>{added}?__go():1)"
    return f"(++{count}>{most}?__go():1)"


def _most(r: _Reader, start: int, rounds: int, making: int) -> int:
    """The rounds a loop may take, by what stands in its body, which begins at a token."""
    T = r.T
    if start >= len(T):
        return making
    for at in range(start + (T[start] == "{"), _end(r, start)):
        if T[at] == "new" and r.toks[at][0] == "word" or T[at] in ("=>", "...") or r.word(at, "function", "yield"):
            return making
        if T[at] in ("[", "{") and at and (T[at - 1] in ("=", "(", ",", "[", ":", "?", "=>", "+=") or T[at - 1] == "return"):
            return making  # a list or an object
    return rounds


def _for(r: _Reader, at: int, number: int, rounds: int, making: int, added: int, steps: int) -> None:
    opened, closed = at + 1, r.partner[at + 1]
    semi = r.inside(opened + 1, closed, ";")
    if len(semi) != 2:
        return  # for ... of, for ... in: as long as its list
    first, last = semi
    T, name = r.T, f"__r{number}"
    test, step, own, ask = T[first + 1:last], T[last + 1:closed], T[first + 1] if last > first + 1 else "", ""
    if len(test) > 2 and _WORD.fullmatch(own) and test[1] in ("<", "<=", ">", ">=") and own not in test[2:] and not any(sign in test for sign in ("&&", "||", "?", "=", ",")):
        amount = {f"{own} ++": "1", f"++ {own}": "1", f"{own} --": "-1", f"-- {own}": "-1"}.get(" ".join(step))
        if amount is None and len(step) > 2 and step[0] == own and step[1] in ("+=", "-=") and own not in step[2:] and not r.inside(last + 1, closed, ","):
            amount = ("(" if step[1] == "+=" else "-(") + r.text(last + 3, closed) + _line(r.text(last + 3, closed)) + ")"
        end = _end(r, closed + 1)
        if amount is not None and not r.acts(first + 3, last) and not (len(step) > 2 and r.acts(last + 3, closed)) and not r.changed([own, *test[2:], *step[2:]], closed + 1, end, test[2] if test[1] == "<" and test[3:] == [".", "length"] else "", own):
            limit, up = r.text(first + 3, last), test[1][0] == "<"
            number_first = T[opened + 1:first] == [T[opened + 1], own, "=", T[first - 1]] and T[opened + 1] in ("let", "var") and _NUMBER.fullmatch(T[first - 1])
            onward = amount == ("1" if up else "-1") or up and len(step) == 3 and step[1] == "+=" and _NUMBER.fullmatch(step[2]) and float(step[2]) > 0
            if number_first and onward and _NUMBER.fullmatch(limit) and abs(float(limit) - float(T[first - 1])) <= 1e5 * abs(float(amount.strip("(-)"))):
                return  # from a number to a number: it ends
            if number_first and amount == "1" and up and test[-2:] == [".", "length"]:
                return  # up to the length of a list, which has an end
            ask = f"__reach({own},({limit}{_line(limit)}),{amount},{'true' if up else 'false'})"
            if amount in ("1", "-1"):
                ask = (f"({limit}{_line(limit)})-{own}" if up else f"{own}-({limit}{_line(limit)})") + f"<{steps}||{ask}" if amount == ("1" if up else "-1") else ask
    fixed = first > opened + 1 and T[opened + 1] == "const"
    if ask and fixed:
        return  # its step sets a name that can't be set: an error of the module's own
    value = f"{name}={ask}" if ask else f"{name}={'[0]' if fixed else '0'},{name}p=__p"
    if first == opened + 1:
        r.before(first, "let " + value)
    elif T[opened + 1] in ("let", "var", "const"):
        r.before(first, "," + value)
    else:  # `i = 0, j = 1` of outer names: done first, then the loop's own names. A name of its own is quick, an outer one is not
        start = r.text(opened + 1, first)
        r.instead(opened + 1, first - 1, f"let {name}q=({start}{_line(start)}),{value}")
    if not ask:
        go = _go(r, name + "[0]" * fixed, name + "p", first + 1, _end(r, closed + 1), _most(r, closed + 1, rounds, making), added)
        written = r.text(first + 1, last)
        if written:
            r.instead(first + 1, last - 1, f"{go}&&({written}{_line(written)})")
        else:
            r.after(first, go)


def counted(source: str, rounds: int = ROUNDS, making: int = MAKING, added: int = ADDED, steps: int = STEPS, length: int = LENGTH, size: int = SIZE) -> str:
    """The module with the count; the same text when it has nothing to count or can't be read."""
    r = _Reader(source)
    if r.partner is None or "__reach" in source:
        return source
    T, partner = r.T, r.partner
    tails = {}
    for at in range(len(T) - 1):
        if r.word(at, "do") and T[at + 1] != ":":  # `do: 3` is a field of an object
            tail = _end(r, at + 1) + 1
            if tail + 1 >= len(T) or T[tail] != "while" or T[tail + 1] != "(":
                return source  # `do if (a) b(); else c(); while (d)`: not read
            tails[tail] = at
    for at in range(len(T) - 1):
        if T[at + 1] == "(" and r.word(at, "while"):
            closed = partner[at + 1]
            test = r.text(at + 2, closed)
            if at in tails:  # do { } while (test) -> for (first round free; test; ) { }
                top = tails[at]
                r.instead(top, top, f"for(let __r{at}=0,__p{at}=__p,__f{at}=1;__f{at}||{_go(r, f'__r{at}', f'__p{at}', top + 1, closed, _most(r, top + 1, rounds, making), added)}&&({test}{_line(test)});__f{at}=0)")
                r.instead(at, closed + (T[closed + 1:closed + 2] == [";"]), "")
            else:
                r.instead(at, closed, f"for(let __r{at}=0,__p{at}=__p;{_go(r, f'__r{at}', f'__p{at}', at + 2, _end(r, closed + 1), _most(r, closed + 1, rounds, making), added)}&&({test}{_line(test)});)")
        elif T[at + 1] == "(" and r.word(at, "for"):
            _for(r, at, at, rounds, making, added, steps)
        elif T[at] in ("push", "unshift", "concat") and at and T[at - 1] == "." and T[at + 1] == "(":
            start, written = r.chain(at - 2), T[at] == "concat" or r.weigh(at + 2, partner[at + 1])
            if start is not None and not written and not r.acts(start, at - 1):  # a list is spread here: what the list grew by
                owner = r.text(start, at - 1)
                r.around(start, partner[at + 1], f"__grown(__len({owner}),", f",{owner})")
            elif start is not None:
                r.around(start, partner[at + 1], "__list(" if T[at] == "concat" else "__long(")
        elif T[at] in _DRAWN and at and T[at - 1] == "." and T[at + 1] == "(":
            start = r.chain(at - 2)
            if start is not None:
                r.around(start, partner[at + 1], "__made(")
        elif T[at] == "set" and at and T[at - 1] == "." and T[at + 1] == "(" and len(r.inside(at + 2, partner[at + 1], ",")) == 1:
            value = r.inside(at + 2, partner[at + 1], ",")[0] + 1
            if T[value:value + 1] and T[value] in ("[", "{", "new"):
                r.weigh(value, partner[at + 1])
        elif T[at] == "repeat" and at and T[at - 1] == "." and T[at + 1] == "(" and partner[at + 1] > at + 2 and not r.inside(at + 2, partner[at + 1], ","):
            r.around(at + 2, partner[at + 1] - 1, "__size(")
        elif T[at] == "add" and at and T[at - 1] == "." and T[at + 1] == "(":
            start = r.chain(at - 2)
            if start is not None:
                r.around(start, partner[at + 1], "__made(")
        elif T[at] == "new" and r.toks[at][0] == "word" and at + 4 < len(T) and T[at + 2] == "." and T[at + 3].endswith("Geometry") and T[at + 4] == "(":
            r.around(at, partner[at + 4], "__made(")
        elif T[at] == "new" and at + 2 < len(T) and T[at + 1].endswith("Array") and T[at + 2] == "(" and partner[at + 2] > at + 3 and not r.inside(at + 3, partner[at + 2], ",") and T[at + 3] != "...":
            r.around(at + 3, partner[at + 2] - 1, "__size(")
        elif T[at:at + 7] == ["Array", ".", "from", "(", "{", "length", ":"]:
            end = next(iter(r.inside(at + 7, partner[at + 4], ",")), partner[at + 4])
            r.around(at + 7, end - 1, "__size(", ",10)")
        elif T[at] in ("[", "{") and at > 1 and T[at - 1] == "=" and T[at - 2] == "]" and partner[at] > at + 1 and r.entry(at - 2):
            r.around(at, partner[at], "__kept(", ",1)")
        elif T[at] == "[" and partner[at] > at and any(True for _ in r.inside(at + 1, partner[at], "...")):
            close = partner[at]
            after = T[close + 1] if close + 1 < len(T) else ""
            before = T[at - 1] if at else ""
            if after not in ("=", "of", "in") and before not in ("let", "const", "var") and not (before in (")", "]") or at and r.toks[at - 1][0] == "word" and before not in _VALUE_BEFORE):
                if r.pattern(at):
                    continue
                r.around(at, close, "__list(")
    if not r.put:
        return source
    out, last_end, anew = [], 0, [(start, end) for start, end, order, _ in r.put if order[0] == 2]
    for start, end, order, text in sorted(r.put, key=lambda place: (place[0], place[2])):
        # Inside a part of a loop's head that was written anew: that one is counted as it stands.
        if start < last_end or order[0] < 2 and any(a < start <= b if order[0] == 0 else a <= start < b for a, b in anew):
            continue
        out += [source[last_end:start], text]
        last_end = max(last_end, end)
    head = _HEAD.format(added=added, steps=steps, length=length, size=size)
    return head + "".join(out) + source[last_end:]
