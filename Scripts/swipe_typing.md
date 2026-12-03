# How does swipe typing know what you meant?

<!-- Video #2. Plain English on purpose: read it in YOUR own way (Hindi lines, jokes, your words).
     [VIS: tool layout | what to show]  tool: manim | screen | stick | card | none   layout: full | split | pip | over
     Flow (creator's): huge number of possibilities -> Step 1 dictionary tree (trie) filters -> Step 2 compare with the
     ideal swipe shape -> Step 3 small neural network picks put / pot / pit from the previous words.
     Lesson from video #1: viewers left after ~10 s. So: NO intro, the hook is ACTION in the first second, the
     question by second 3, the first step by ~15 s. -->

**Project:** swipe_typing  ·  **Target length:** ~90 s  ·  **Default layout:** split (graphic top, you bottom)
**Topic words** (for the transcriber): swipe typing, glide typing, gesture typing, keyboard, trie, dictionary tree,
root node, branches, ideal swipe, shape, score, neural network, language model, put, pot, pit, Gboard, QuickPath
**Source** (small on screen, optional): Google Research, "The Machine Intelligence Behind Gboard"

---

## 1. Hook (0–6 s): your phone screen, then you
**SAY:** *(swipe)* I just swiped the word "magic". My finger slid over 14 letters, and the keyboard picked exactly
the right 5. Feels like magic, right? It's not. Let me show you.
[VIS: screen full → split | open on your phone screen recording mid-swipe (no intro), swipe trail visible; the
recording freezes, and every key the trail touched lights up one by one with a counter "14 letters"; then only
M-A-G-I-C stay lit, the rest fade → "5". Big "?" as we cut to you.]
*(I'll count the real keys from your recording and fix the number.)*

## 2. Why it's hard (6–16 s)
**SAY:** From those 14 letters, you can make more than 16,000 different letter combinations. For a longer word,
it's lakhs. And your keyboard checks this in milliseconds, for every single word.
[VIS: manim split | the swipe line from the hook; random combos spill out fast ("mnb", "mvcag", "bvfgi"…), a counter
races 100 → 16,384 → "lakhs"; a stopwatch "~0.05 s"]

## 3. Step 1: the dictionary tree (16–38 s)
**SAY:** Step one: throw away the nonsense. The keyboard keeps the whole dictionary in a special tree, called a
trie. At the top there's a root. From it, up to 26 branches, one for each letter. Every branch splits again into up
to 26. Follow a path down, and you spell a real word. So now, as your finger moves, the keyboard walks down this tree
and only follows branches that are real words. "M-N-B"? No word starts like that, so that whole branch is cut. In a
split second, lakhs of combinations drop to maybe 50 to 200 real words.
[VIS: manim split | root node → 26 small branches (A…Z) → one branch opens into more (M → A → G → I → C lights up as a
word); then the swipe line runs and branches that don't match turn red and snap off; candidate counter "lakhs →
~150"; little word chips pile up: magic, manic, mafia, magnetic, mimic…]

## 4. Step 2: the perfect swipe (38–55 s)
**SAY:** Step two: shapes. For every word, the keyboard knows its perfect swipe: straight lines from one letter to
the next. So it lays your swipe on top of each word's perfect swipe and gives it a score. Closer shape, higher
score. Where you start and where you stop matter a lot.
[VIS: manim split | keyboard grid; your wobbly swipe in white; the perfect "magic" path in yellow straight lines
lands on top → "92%"; "manic" path → "64%", "mimic" → "41%"; small start/end dots glow]

## 5. Step 3: put, pot or pit? (55–78 s)
**SAY:** But here's a problem. Swipe "put", "pot" and "pit". U, O and I sit right next to each other, so all three
shapes are almost the same. The shape score can't decide. So step three: a small neural network that runs right on
your phone. It looks at the words you typed before. "I will … it on the table"? That's "put". "Cook rice in a …"?
That's "pot". Shape score plus this language score, and the top word wins.
[VIS: manim split | three nearly identical paths P-U-T / P-O-T / P-I-T overlap, scores 88 / 87 / 87 "?!"; a small
neural-net (3 layers of dots) takes in "I will ___ it on the table" → "put" jumps to the top; second example →
"pot" jumps]

## 6. Payoff + ending (78–90 s)
**SAY:** And the words that came second and third? Those are the suggestions you see above your keyboard. So:
filter with the tree, score the shape, then let the neural network guess from context. Now try it: swipe "pot" and "put"
and watch the suggestion bar. And comment the one word your keyboard always gets wrong.
[VIS: manim split → you | the suggestion bar slides in: "pot | **put** | pit"; recap card with 3 chips: "1 Tree
filter · 2 Shape score · 3 Context score"]

---
**Facts check (so you can explain confidently):**
- **Count from the hook:** a path over 14 keys has 2^14 = 16,384 letter subsets (keeping their order); 20 keys →
  over 10 lakh. That's where "lakhs" comes from, and it's honest.
- **Trie:** "up to 26 branches" is the correct way to say it: real tries only store branches that lead to real words
  (there's no "Q → X" branch). Big keyboards like Gboard store the dictionary as a compressed version of this idea (a
  finite-state transducer), but a trie is the simple, correct way to explain it.
- **50–200 words:** a fair rough number for "words that survive the filter"; it changes with word length and how
  messy the swipe is. Say "maybe" or "around" on camera.
- **Perfect swipe** = straight lines through the key centres. Researchers call it the word's "template"; the classic
  method (SHARK2, IBM research) compares the shape and the location of your swipe to each template.
- **Neural network:** older keyboards used simple word-pair statistics (n-grams); newer ones add small neural
  language models that run on the phone. "Small neural network on your phone" is right.
- In real keyboards the steps run together, not strictly one after another. Explaining them as 3 steps is a fair
  simplification.
- The suggestion bar really shows the next-best candidates. That's a nice "aha" to end on.

**What we take from the reference short (iGeeksBlog, "How iPhone Swipe Typing Actually Works", ~100 s):**
- It works because it's REAL: actual phone screen + hand, the finger's messy letters ("hgftrerty") typed out, then
  the perfect path drawn in yellow on the real keyboard. We do the same, plus Manim for the trie and the scores.
- It shows the research paper (SHARK2) for 2 s: cheap credibility. We'll flash it in step 2.
- Context is shown inside a chat app ("good or god?"). We show put / pot in a chat bubble too.
- What we do differently: you on camera, the dictionary tree (they skip it), put/pot/pit, and the suggestion-bar
  payoff. Different example word ("magic", not "hello") and a different ending line, so it doesn't feel copied.

**Notes for the edit:**
- **Hook:** we start ON the swipe. No "hi guys", no question card first. The freeze + light-up of 14 keys is the
  visual hook; your voice lands the question by ~3 s.
- Graphics: Manim only, no 3D (a real phone screen beats a 3D phone here). The keyboard grid is built once and reused
  in every scene, same idea as the fixed phones in AirDrop.
- Music: calm, no vocals, 22 dB under your voice (fixed in the editor now). Soft "snip" when trie branches cut, a
  "ding" when "put" wins.

**Recording checklist:**
1. **Phone screen recording** (iPhone: Control Center → Screen Recording). Swipe "magic" slowly 2–3 times, then "pot", "put", "pit", then a full
   sentence like "I will put it on the table" at normal speed. Make sure the swipe trail is on (Gboard: Settings →
   Glide typing → Show gesture trail).
2. **You on camera:** MacBook webcam like last time is fine. Start talking right away, keep energy high in the first
   line. Say "cut it" for retakes, as before.
