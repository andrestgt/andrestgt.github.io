#!/usr/bin/env python3
from pathlib import Path

file = Path(r'C:/Users/andre/Documents/andrestgt.github.io/travels/laos-thailand-2002/index.md')
text = file.read_text(encoding='utf-8')

replacements = [
    # 1
    ("There's a decent number of", "There are a decent number of"),
    # 2
    ("which was really interesting and, surprisingly, not unpleasant.",
     "which was really interesting and, surprisingly, enjoyable."),
    # 3
    ("it leaves you with a wonderful feeling", "you're left with a wonderful feeling"),
    # 4
    ("gorgeous river along a pothole-ridden track", "gorgeous river on a pothole-ridden track"),
    # 5
    ("sitting like a sardine on tight wooden benches", "sitting like sardines on cramped wooden benches"),
    # 6
    ("with sandbanks along the Mekong, but over the seven hours it barely changed.",
     "with sandbanks lining the Mekong, but over seven hours the scenery barely changed."),
    # 7
    ("won't turn even more into a hub", "won't become even more of a hub"),
    # 8
    ("Relatively few people climb all the way up, though to the top level of the falls",
     "Relatively few people, though, climb all the way to the top level of the falls"),
    # 9
    ("a tree that hangs out over the cliff from which the water plunges down.",
     "a tree that overhangs the cliff from which the water plunges."),
    # 10
    ("from the (not full (!!)) bus, occupied only by tourists",
     "from the half-empty bus, which was occupied only by tourists"),
    # 11
    ("firmly in Farang hands", "firmly in the hands of Farangs"),
    # 12
    ("Down below, in front of the cave, you can have a lovely swim",
     "At the foot of the cave, you can enjoy a lovely swim"),
    # 13
    ("24 km outside (around 45 minutes by tuk-tuk)", "24 km outside the city (around 45 minutes by tuk-tuk)"),
    # 14
    ("very impressive Buddhist and Hindu sculptures, well worth the detour.",
     "very impressive Buddhist and Hindu sculptures, which are well worth the detour."),
    # 15
    ("eating all the more lavishly, whenever the chance arose",
     "eating all the more lavishly whenever the chance arose"),
    # 16
    ("at very salty, almost European prices", "at very steep, almost European prices"),
    # 17 skipped per user request
    # 18
    ("on the Mekong's bank.", "on the bank of the Mekong."),
    # 19
    ("I shared, with Florent (France) and Tamara (Switzerland), a wonderful large suite",
     "I shared a wonderful large suite with Florent (France) and Tamara (Switzerland)"),
    # 20 - em dash removed, comma instead
    ("There isn't much choice in Champasak, less for food than for accommodation.",
     "There isn't much choice in Champasak, even less for food than for accommodation."),
    # 21
    ("the boat trip wasn't any more expensive, but certainly nicer, than the bus ride.",
     "the boat trip was no more expensive than the bus ride, but certainly nicer."),
    # 22
    ("We stayed on the north coast of Don Det", "We stayed on the north shore of Don Det"),
    # 23
    ("the rare Irrawady dolphins", "the rare Irrawaddy dolphins"),
    # 24 - em dash removed, comma instead
    ("and you can even look at an ancient locomotive from colonial times, because Don Khon was the only place in Laos where the French laid tracks.",
     "and you can even see an ancient locomotive, a remnant from when the French laid tracks here, the only place in Laos where they did so."),
    # 25
    ("even drove us free of charge in the morning to the market",
     "even drove us to the market in the morning free of charge"),
    # 26
    ("the best raw spring rolls I ate in Laos.", "the best raw spring rolls I had in Laos."),
    # 27
    ("I'd actually wanted to stop here", "I'd originally wanted to stop here"),
    # 28
    ("but annoyingly the border was closed", "but frustratingly, the border was closed"),
    # 29
    ("instead, it's all the more wonderful simply to enjoy the relaxed, unspoilt atmosphere",
     "instead, which makes it all the more wonderful to simply enjoy the relaxed, unspoilt atmosphere"),
    # 30
    ("less because of high tourist numbers, and more because travellers are distributed less evenly across the small Lao towns than in other countries.",
     "less because of high tourist numbers than because travellers are distributed less evenly across Laos's small towns than elsewhere."),
    # 31
    ("Lao food isn't exactly spectacular, with the exception of Vientiane and, to a lesser extent, Luang Prabang.",
     "Lao food isn't exactly spectacular, except in Vientiane and, to a lesser extent, Luang Prabang."),
    # 32
    ("or rather: wouldn't even be possible.", "or rather, wouldn't even be possible."),
]

for old, new in replacements:
    if old not in text:
        print(f"WARNING: not found: {old!r}")
    else:
        text = text.replace(old, new)
        print(f"OK: replaced {old!r}")

file.write_text(text, encoding='utf-8')
print("Done.")
