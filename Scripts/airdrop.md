# How does AirDrop send a 1 GB video in seconds, without internet?

<!-- Video #1. Plain English on purpose: read it in YOUR own way (Hindi lines, jokes, your words). After recording,
     I compare this script with what you actually said to learn your tone.
     [VIS: tool layout | what to show]  tool: manim | 3d | stick | card | none   layout: full | split | pip | over
     Manim scenes use the POLISH KIT (glow, kit phones, packets with trails). No Apple logo / UI screenshots.
     v3 (creator's flow): hook question -> "how can 2 phones share without internet?" -> options: cable, Bluetooth,
     same router (LAN) -> AirDrop mixes the ideas -> how -> why fast -> end. -->

**Project:** airdrop  ·  **Target length:** 75–85 s  ·  **Default layout:** split (graphic top, you bottom)
**Topic words** (for the transcriber): AirDrop, Bluetooth, Bluetooth Low Energy, Wi-Fi, direct mode, private
network, security keys, megabits, megabytes, router, local area network, LAN, data cable, earbuds, beacon, encryption, certificate,
Quick Share, Android, iPhone
**Source** (small on screen, optional): Apple Platform Security guide; TU Darmstadt "Open Wireless Link" research

---

## 1. Hook (0–8 s): you, full screen
**SAY:** Have you ever thought about it? You AirDrop a 1 GB video, and it's done in under a minute, with no internet.
How is that even possible? And if you turn off Bluetooth, AirDrop stops working. So is AirDrop really sending your
file over Bluetooth? Let's see.
[VIS: 3d split | premium phone, AirDrop progress bar fills fast, timer "0:35", badge "No internet"; on "turn off
Bluetooth" a Bluetooth toggle flips off and the bar freezes with a red "?"]

## 2. The real question (8–12 s)
**SAY:** First, let's think: how can two phones share data without the internet at all?
[VIS: manim split | two kit phones, a crossed-out cloud between them, big "?"; an "Options" list starts (empty)]

## 3. Option 1: a data cable (12–16 s)
**SAY:** The simplest way is a data cable. Plug both phones in, and data flows fast. But, well, it's a wire.
[VIS: manim split | a cable draws between the phones, fast packets; list item "1. Cable: fast, but wired"]

## 4. Option 2: Bluetooth (16–28 s)
**SAY:** Wireless? The first thing that comes to mind is Bluetooth. But Bluetooth was built to save battery. Earbuds,
keyboards, a mouse: they run for hours on tiny batteries. So it's slow, around 2 megabits per second. That 1 GB
video would take about an hour.
[VIS: manim split | cable fades; earbuds / keyboard / mouse icons with full battery bars; a thin blue link with a
trickle of packets, badge "~2 Mbps (0.25 MB/s)", timer spins to "~1 hr"; list item "2. Bluetooth: wireless, but slow"]

## 5. Option 3: the same Wi-Fi router (28–38 s)
**SAY:** Another option: connect both phones to the same Wi-Fi router. The router and the two phones form a small
local area network, and data goes from one phone to the router and straight to the other phone. No internet needed,
and it's fast. But you need a router.
[VIS: manim split | router appears above, wide green Wi-Fi links to both phones, dashed box "LAN"; packets go phone
→ router → phone; the cloud stays crossed out; list item "3. Same router: fast, but needs a router"]

## 6. AirDrop mixes the ideas (38–44 s)
**SAY:** AirDrop takes the best of both. It uses Bluetooth to find nearby phones, and Wi-Fi to send the file. But
without any router: the two phones build their own private Wi-Fi network.
[VIS: manim split | the three list items; "Bluetooth" and "Wi-Fi" light up and slide together into one card
"AirDrop = Bluetooth to find + Wi-Fi to send"; the router gets a red cross ("No router")]

## 7. How it works (44–68 s): the main part
**SAY:**
**Find:** When you open AirDrop, your phone quietly shouts over Bluetooth: "Anyone nearby?" There's no pairing like
with your earbuds. It's just a shout and a reply. And if the other phone is on "Contacts Only", it replies only if
your number is in its contacts.
**Wake up:** That shout is like a doorbell. It tells the other phone to switch its Wi-Fi into a special direct mode,
where phones talk to each other without any router.
**Meet on Wi-Fi:** Now the two phones find each other again, this time on Wi-Fi. They agree on a channel and give
each other addresses, so they're on their own tiny private network. No router, no internet.
**Lock:** Then they swap security keys to prove who they are, and lock the link with encryption. You tap "Accept",
and the file starts flying, over Wi-Fi, not Bluetooth.
[VIS: manim split | step chip top-left (Find / Wake up / Meet on Wi-Fi / Lock);
 Find = blue BLE pulses from your phone, "Anyone nearby?" bubble, two phones reply, one stays dim "not in contacts";
        crossed-out "pairing" tag;
 Wake up = doorbell icon on the pulse, phone B's Wi-Fi icon lights green, tag "Direct Wi-Fi mode";
 Meet on Wi-Fi = green beacon rings from both phones, channel tag; router silhouette greyed out; small address tags
        pop on each phone; dashed box around just the two phones "private network";
 Lock = two key cards swap, padlock snaps onto a wide glowing green link, "Accept" pill pulses; the thin
        blue Bluetooth link fades out. No brand names on screen in this scene.]

## 8. Why it's fast + ending (68–80 s): graphic, then you full screen
**SAY:** And Wi-Fi is a much wider road than Bluetooth, so you get tens of megabytes every second, depending on your
phone. That's why 1 GB takes under a minute. So, Bluetooth to find, Wi-Fi to send. Android's Quick Share works the
same way. Follow for more on how your phone actually works.
[VIS: manim split → card over | roads: Bluetooth = 1 thin lane with a trickle, Wi-Fi = wide multi-lane road flooded
with packets, badge "tens of MB/s"; timers "~1 hr" vs "under 1 min" (AirDrop one ticks); then you full screen with
summary card "Bluetooth → find / Wi-Fi → send", lower text "Android: Quick Share"]

---
**Facts check (so you can explain confidently):**
- **Why the video says "direct Wi-Fi mode" and no brand name:** the idea is the same everywhere, only the name differs.
  AirDrop's mode is AWDL (Apple Wireless Direct Link); Android's Quick Share uses Wi-Fi Direct (or a hidden hotspot),
  where one phone quietly plays a mini router. Both = a private phone-to-phone Wi-Fi network, no real router. If a
  comment asks "what's it called?", that's the answer.
- Security keys: AirDrop uses Apple-signed certificates (that's how the friend's name and photo show up); Quick Share
  uses its own key exchange. Both end with an encrypted link, so "swap security keys" is true for both.
- **Bluetooth does NOT set up the Wi-Fi network.** It only does discovery: a broadcast (BLE advertisement), not a paired
  connection. Its job is to find the phone and wake up its Wi-Fi in the direct mode. The setup itself (beacons, channel,
  timetable, addresses, certificates, encryption) happens over Wi-Fi. So say "Bluetooth finds and wakes up",
  not "they talk over Bluetooth to set up Wi-Fi".
- Both Bluetooth and Wi-Fi must be ON for AirDrop; that's why turning off Bluetooth stops it (no way to find anyone).
- "Contacts Only": the BLE signal carries short scrambled (hashed) bits of your phone number/email; the receiver checks
  them against its contacts.
- Bluetooth file transfer: real-world ~2 Mbps = ~0.25 MB/s, so 1 GB ≈ 8,000 Mb ÷ 2 ≈ 4,000 s ≈ 1 hour.
- Same-router LAN: data goes phone → router → phone and never reaches the internet. AirDrop removes the router from the
  middle.
- AWDL details (TU Darmstadt research): special Wi-Fi beacons on a "social" channel (6, 44 or 149); phones sync to a
  shared schedule of short listening windows (~16 ms); no access point, no network name, no password, no DHCP; each
  phone uses an IPv6 link-local address (starts with fe80::). The file then goes over HTTPS (TLS).
- If someone asks in the comments: your phone stays on home Wi-Fi during AirDrop; the chip time-shares between both.
- AirDrop speed: typically tens of MB/s, depends on the phone models and distance.
- **Units:** Mbps = megaBITS per second, MB/s = megaBYTES per second; 8 bits = 1 byte.
- Android's Quick Share = same idea (Bluetooth to find, Wi-Fi Direct/hotspot to send). Pixel 10 and Pixel 9 can also
  send to iPhones over AirDrop (iPhone set to "Everyone for 10 minutes").

**Notes for the edit:**
- The "Options" list (cable / Bluetooth / router) stays on screen across scenes 3–6 and builds up, so the viewer sees
  AirDrop picking from it.
- Music: light, techy, low under the voice. Soft "pop" when the made-up addresses appear, a "click" for the padlock.
- Punch-in zoom on "So is AirDrop really sending your file over Bluetooth?" and on "takes the best of both".
- Hook timer must be readable instantly; it comes back in scene 8 as the payoff.
- Recording: phone vertical at eye level, face in the top third, quiet room, 2–3 s of silence first. Re-say any line
  you stumble on; I'll cut the bad takes.
