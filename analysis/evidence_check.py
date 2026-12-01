"""Two numbers in Section 4.2 that had no script in the hackathon repository.

  1. How often a correct quiz answer means the concept was learned. Each child gets one explanation of its frontier
     concept (the first concept it does not already know, prerequisite mastered), then a quiz; if correct, a second
     quiz. We count how often the concept is truly mastered after one and after two correct answers. Bayes' rule
     with the stated slip and guess rates and a prior of about 0.40 predicts 0.71 and 0.90.
  2. The five-rule teacher's quiz share on the 400 held-out children (seeds 5001-5400).

    PYTHONPATH=src:teachers python analysis/evidence_check.py

(This is a reconstruction: the report's 70.0% on 4,999 children and 89.5% on 3,531 came from an unpublished
script with a slightly different sample. This version gives 70.3% and 90.0% on 20,000 children.)
"""
import tutor2 as t, planned_ref as Q

FIVE_RULES = dict(confirm=2, final=0, review=0, maxexpl=2, diag=True, prereq=True)


def evidence(seeds):
    n1 = m1 = n2 = m2 = 0
    for sd in seeds:
        s = t.Sim(str(sd)); k = s.p["m0"]
        if k >= t.K or not s.mastered_ok(k):
            continue
        s.explain(k)
        if not s.quiz(k)[0]:
            continue
        n1 += 1; m1 += s.state[k] == "mastered"
        if not s.quiz(k)[0]:
            continue
        n2 += 1; m2 += s.state[k] == "mastered"
    return n1, m1 / n1, n2, m2 / n2


def quiz_share(seeds, **knobs):
    calls = {"quiz": 0, "all": 0}
    oq, oe, oc = t.Sim.quiz, t.Sim.explain, t.Sim.correct
    def q(self, k): calls["quiz"] += 1; calls["all"] += 1; return oq(self, k)
    def e(self, k): calls["all"] += 1; return oe(self, k)
    def c(self, k, b): calls["all"] += 1; return oc(self, k, b)
    t.Sim.quiz, t.Sim.explain, t.Sim.correct = q, e, c
    try:
        for sd in seeds:
            Q.run(sd, **knobs)
    finally:
        t.Sim.quiz, t.Sim.explain, t.Sim.correct = oq, oe, oc
    return calls["quiz"] / calls["all"]


if __name__ == "__main__":
    n1, p1, n2, p2 = evidence(range(1, 20001))
    print(f"after one explanation + one correct answer:  learned {p1:.1%}  ({n1:,} children)")
    print(f"after two correct answers in a row:          learned {p2:.1%}  ({n2:,} children)")
    print(f"Bayes, prior 0.40:  one {0.9*0.4/(0.9*0.4+0.25*0.6):.2f}, two {0.81*0.4/(0.81*0.4+0.0625*0.6):.2f}")
    print(f"five-rule teacher quiz share, seeds 5001-5400: {quiz_share(range(5001, 5401), **FIVE_RULES):.0%}")
