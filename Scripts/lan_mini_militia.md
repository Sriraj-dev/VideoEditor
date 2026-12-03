# How did we play Mini Militia without internet? (Networking, Part 1: the Local Area Network)

<!-- Video #1. Written in plain English on purpose: read it in YOUR own way (Hindi lines, jokes, your words). After
     recording, I compare this script with what you actually said to learn your tone.
     [VIS: tool layout | what to show]  tool: manim | 3d | stick | card | none   layout: full | split | pip | over
     No game footage/logo/characters (copyright): the "game" is shown with our own stick figures. -->

**Project:** lan_mini_militia  ·  **Target length:** 60–75 s  ·  **Default layout:** split (graphic top, you bottom)
**Series:** Networking. Part 1 = LAN, Part 2 = how data crosses networks (the internet)
**Topic words** (for the transcriber): Mini Militia, LAN, local area network, router, hotspot, Wi-Fi, IP address,
Ethernet, packets, radio waves, 192.168
**Source** (small on screen, optional): none needed

---

## 1. Hook (0–5 s): you, full screen
**SAY:** Remember playing Mini Militia with your friends, with no internet at all? Ever wondered how your moves
were reaching their phones?
[VIS: stick over | 3 stickmen sitting in a circle holding phones, tiny yellow dots zipping between the phones;
one shouts "Headshot!" in a bubble]

## 2. The old days: a wire (5–14 s)
**SAY:** Let's go back. Early on, if two computers wanted to talk, you connected them with a cable. Data went
through the wire, from one machine to the other.
[VIS: manim split | two computer icons appear, a cable draws between them, a data packet travels along it, both ways]

## 3. Five machines = a network (14–22 s)
**SAY:** Now connect five computers like that, and any one of them can send data to any other. That's it. That's
a network. And because it's all in one place, we call it a Local Area Network, a LAN.
[VIS: manim split | three more computers pop in, cables draw to a central box; packets hop A→D, C→B;
a dashed box surrounds all five with the label "LAN = Local Area Network"]

## 4. Today: the router (22–32 s)
**SAY:** Today we don't need all those wires. A router does the same job, wirelessly. It talks to every device
using radio waves, that's what Wi-Fi is. And when you turn on your phone's hotspot, your phone literally becomes
the router.
[VIS: manim split | the cables fade away, the centre box becomes a router icon with radio rings pulsing out to the
5 devices; then the router morphs into a phone with a hotspot icon, label "Hotspot = your phone is the router"]

## 5. Addresses: the router is a postman (32–48 s)
**SAY:** But how does the router know who's who? When you join, the router gives your device a local address,
something like 192.168.1.5. Your friend gets .6, another friend gets .7. Now every move you make in the game is
broken into small packets, each with the address it's going to. The router reads the address and delivers it,
exactly like a postman.
[VIS: manim split | each device gets an address tag (…1.5, …1.6, …1.7) one by one; a packet labelled
"to: 192.168.1.6 | jump!" leaves .5, goes to the router, the router "reads" it (tiny magnifier), then delivers it to
.6; then several packets fly in quick succession]

## 6. The aha (48–58 s)
**SAY:** And here's the best part. Your data never leaves the room. It never goes to the internet at all. That's
why it works with no internet, and why it's so fast, with almost no lag.
[VIS: manim split | zoom out: the LAN inside a "room" outline; a faded internet cloud far away with a red cross on
the path to it; a small latency badge "~2 ms" next to the LAN vs "~50 ms" next to the cloud]

## 7. Limits, one line (58–63 s)
**SAY:** The catch? Everyone has to be close by, on the same network.
[VIS: card over | keyword pop "Same network only"]

## 8. Cliffhanger (63–70 s): you, full screen
**SAY:** But what if your friend is in another city, on a totally different network? How does your data find
them? That's Part 2. Follow so you don't miss it.
[VIS: none | lower text "Part 2: how data travels between networks"]

---
**Facts check (so you can explain confidently):**
- Wi-Fi = radio waves (2.4 GHz or 5 GHz). Wired devices use Ethernet cables. The router handles both.
- The router hands out local addresses automatically (this is called DHCP; you don't need to say the name).
  Addresses like 192.168.x.x only work inside your own network.
- In a hotspot game, one phone usually "hosts" the match and the others connect to it; all their game packets go
  through the hotspot phone.
- Same *mobile data* is NOT the same network: each phone talks to the carrier separately, so you can't play LAN
  games that way. One phone's hotspot creates the LAN.
- LAN latency is a few milliseconds; over the internet it's usually tens of milliseconds.

**Notes for the edit:**
- Music: light, playful, low under the voice. Soft "pop" when each address tag appears.
- Punch-in zoom on "your phone literally becomes the router" and on "never leaves the room".
- Recording: phone vertical at eye level, face in the top third, quiet room, 2–3 s of silence first. Re-say any line
  you stumble on; I'll cut the bad takes.
