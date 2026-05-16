import os, sys
from anthropic import Anthropic
from dotenv import load_dotenv
load_dotenv()
MODEL = "claude-sonnet-4-20250514"

def claude(prompt, system="", max_tokens=2000, tools=None, messages=None):
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        sys.exit("Set ANTHROPIC_API_KEY (copy .env.example to .env).")
    c = Anthropic(api_key=key)
    kw = dict(model=MODEL, max_tokens=max_tokens,
              messages=messages or [{"role": "user", "content": prompt}])
    if system: kw["system"] = system
    if tools: kw["tools"] = tools
    r = c.messages.create(**kw)
    if tools: return r
    return "".join(b.text for b in r.content if b.type == "text")



import heapq, itertools, json, re

class Scheduler:
    def __init__(self):
        self.q, self.c = [], itertools.count()

    def _priority(self, desc):
        raw = claude(f"Rate task urgency 1(low)-10(high), reply with only the "
                     f"number:\n{desc}")
        m = re.search(r"\d+", raw)
        return -int(m.group(0)) if m else -5  # negative => max-heap

    def add(self, desc):
        heapq.heappush(self.q, (self._priority(desc), next(self.c), desc))
        print(f"[queued] {desc}")

    def run(self):
        while self.q:
            pri, _, desc = heapq.heappop(self.q)
            print(f"\n[executing pri={-pri}] {desc}")
            result = claude(f"Complete this task concisely: {desc}")
            print(result)
            for nxt in self._spawn(desc, result):
                self.add(nxt)

    def _spawn(self, desc, result):
        raw = claude(f"Given task '{desc}' and result, list up to 2 follow-up "
                     f"tasks as a JSON array (or [] if none).\n{result[:1000]}")
        m = re.search(r"\[.*\]", raw, re.DOTALL)
        try: return json.loads(m.group(0))[:2] if m else []
        except Exception: return []

if __name__ == "__main__":
    s = Scheduler()
    s.add("Draft a launch checklist for a new API product")
    s.run()
