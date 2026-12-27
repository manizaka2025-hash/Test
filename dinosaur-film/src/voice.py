# Records the narration with Kokoro (am_michael). Needs kokoro-onnx, soundfile and the v1.0 model files:
# github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0 ; python3 src/voice.py <model dir>
import json, os, sys
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
k = Kokoro(sys.argv[1] + '/k.onnx', sys.argv[1] + '/v.bin')
# The first 11 lines sit at fixed times. After that: pause before the line (s), speed, line. [id] names the shot it opens.
LINES = [(4.0, .90, 'Right now, you are watching the most important rock in the history of life on Earth.'),
 (11.3, .85, 'It has no name.'), (13.6, .88, 'It has been drifting through space for millions of years.'),
 (18.7, .86, 'It has never harmed anything.'), (22.6, .80, 'In a few seconds... that will change.'),
 (27.3, .88, 'This is the story of the worst day the dinosaurs ever had.'), (33.0, .86, 'And, strangely, the reason you are here to hear it.'),
 (45.0, .92, 'Sixty-six million years ago, the Earth is warm and green.'), (49.65, .95, 'There is little or no ice at the poles.'),
 (52.7, .95, 'A shallow sea has spent ages splitting North America apart.'), (56.8, .95, 'And everywhere, there are dinosaurs.')]
REST = [
 (2.3, .92, 'Triceratops graze through ferns, their frills catching the morning light.', 'graze'),
 (.6, .92, 'Duck-billed herds call to one another across the floodplains.', 'herd'),
 (1.0, .90, 'At the edge of the trees, Tyrannosaurus rex waits, with a bite strong enough to crush bone.', 'rexwait'),
 (1.1, .92, 'Overhead, flying reptiles ride the warm air.', 'fly'),
 (.5, .92, 'In the oceans, giant marine reptiles hunt.', 'ocean'),
 (.8, .85, 'Down in the shadows, small furry mammals keep very, very quiet.', 'shadow'),
 (1.3, .92, 'Dinosaurs have ruled the land for more than 150 million years.', 'bars'),
 (.5, .92, 'Humans have existed for about 300,000.', ''),
 (.8, .92, 'If anyone had been there to bet on the future, the dinosaurs would have been the safest bet imaginable.', ''),
 (2.6, .84, 'Far above them, something is coming.', 'visitor'),
 (.8, .90, 'It is an asteroid about ten kilometres wide.', 'everest'),
 (.3, .90, 'Set it down on the ground, and it would stand taller than Mount Everest.', ''),
 (1.2, .92, 'It is travelling at around twenty kilometres every second.', 'speed'),
 (.4, .92, 'That is fast enough to cross Pakistan from north to south in about a minute and a half.', ''),
 (1.2, .88, 'For months, it may be nothing but a faint dot in the night sky.', 'dot'),
 (.7, .85, 'Then a bright star.', ''),
 (.7, .88, 'No creature looking up can understand what it means.', ''),
 (.6, .84, 'There is no warning, and nowhere to go.', ''),
 (3.2, .90, 'In its final moments, it tears through the atmosphere in just seconds.', 'entry'),
 (9.2, .86, 'It strikes the shallow sea off what is now the Yucatan Peninsula, in Mexico.', 'yucatan'),
 (.9, .88, 'The energy released is estimated at around one hundred million megatons.', 'energy'),
 (.4, .88, 'That is billions of times the power of the bomb dropped on Hiroshima.', ''),
 (1.1, .88, 'The asteroid is destroyed almost instantly. So is the ground beneath it.', 'ground'),
 (.5, .90, 'Rock melts, boils and flies into the sky.', ''),
 (.6, .88, 'Within minutes, a wound opens in the planet that will settle into a crater about 180 kilometres across.', 'crater'),
 (1.5, .90, 'Deep rock from kilometres below rebounds upward like water after a stone is dropped, then collapses outward again.', 'rebound'),
 (1.8, .85, 'For anything nearby, there is no escape and no time to be afraid.', 'aftermath'),
 (.7, .85, 'But for the rest of the world, the nightmare is only beginning.', ''),
 (2.2, .90, 'First, the ground shakes, with earthquakes far stronger than any in human history.', 'rings'),
 (1.0, .88, 'Then the sea moves.', 'wave'),
 (.6, .90, 'Enormous tsunamis, hundreds of metres high near the impact, race across the Gulf and slam into distant coasts.', ''),
 (3.0, .84, 'And then the sky turns against the land.', 'sky'),
 (.8, .90, 'Molten debris blasted into space begins to fall back down.', 'beads'),
 (.5, .90, 'As it drops, it cools into countless tiny glass beads. Each one heats the air as it re-enters.', ''),
 (.5, .88, 'All together, they make the sky glow like the inside of an oven.', 'oven'),
 (1.8, .88, 'In many places, forests may have caught fire.', 'fire'),
 (.6, .88, 'Animals in the open had little chance.', ''),
 (.5, .86, 'Those that could burrow, dive or hide underground had a slim one.', 'hide'),
 (1.5, .84, 'Yet even this was not the deadliest part.', 'quiet'),
 (.8, .82, 'The real killer arrived quietly.', ''),
 (4.0, .88, 'The asteroid hit one of the worst places it could have. The rocks there were rich in sulphur.', 'sulphur'),
 (.8, .88, 'The impact threw that sulphur, along with soot and fine dust, high into the atmosphere.', 'veil'),
 (.4, .86, 'There, it wrapped the planet in a veil that blocked the Sun.', ''),
 (2.2, .84, 'Days became dim. Temperatures plunged. Acid rain fell.', 'dim'),
 (.7, .90, 'Some studies suggest that plants could barely photosynthesise for up to two years.', ''),
 (1.3, .84, 'Without sunlight, plants died.', 'chain'), (.6, .84, 'Without plants, the plant eaters starved.', ''),
 (.6, .84, 'Without plant eaters, the hunters starved too.', ''),
 (1.2, .88, 'In the oceans, the plankton that fed almost everything collapsed, and the food chain fell apart from the bottom up.', 'plankton'),
 (4.2, .84, 'The mightiest animals on Earth were not beaten in a fight.', 'lone'), (.7, .82, 'Most of them simply ran out of food.', ''),
 (2.0, .86, 'When it was over, about three out of every four species on the planet were gone.', 'species'),
 (5.0, .84, 'But life did not end.', 'nose'),
 (.9, .90, 'Small animals needed less food. Some could shelter underground or in water.', 'small'),
 (.5, .90, 'Creatures that ate seeds, insects or rotting matter could get by while the world was dark.', ''),
 (1.0, .88, 'Turtles made it.', 'turtle'), (.6, .88, 'Crocodiles made it.', 'croc'), (.6, .88, 'Small mammals made it.', 'mam'),
 (1.2, .82, 'And so did some dinosaurs.', 'bird'),
 (3.0, .88, 'The bird outside your window is a living dinosaur.', ''), (.5, .88, 'The family never completely disappeared.', ''),
 (1.3, .90, 'With the giants gone, mammals had room to grow.', 'grow'),
 (.4, .88, 'Over millions of years, they became whales, elephants, bats, monkeys and, eventually, us.', 'parade'),
 (3.2, .90, 'How do we know any of this?', 'cliff'), (.5, .90, 'Part of the answer is a thin layer of clay, found in rocks around the world.', ''),
 (.9, .92, 'In 1980, a team including Luis and Walter Alvarez reported that it was unusually rich in iridium, a metal rare in Earth\'s crust but more common in asteroids.', 'iridium'),
 (.7, .92, 'About a decade later, scientists linked it to the buried crater in Mexico.', 'buried'),
 (1.0, .92, 'Volcanic eruptions in India were also stressing the planet at the time, and researchers still discuss how much they mattered.', 'india'),
 (.5, .90, 'But most see the asteroid as the main blow.', ''),
 (2.4, .86, 'The dinosaurs ruled for over 150 million years, and their world changed in a single day.', 'pullback'),
 (.9, .86, 'We have one thing they never had.', 'lookup'), (.6, .84, 'We can look up, understand what we see, and prepare.', ''),
 (1.4, .90, 'In 2022, NASA deliberately crashed a spacecraft into a small asteroid, and changed its path.', 'dart'),
 (2.6, .82, 'The next time a rock comes our way, someone will be watching.', 'watch')]
SAY = {'Yucatan': 'Yucatan', 'sulphur': 'sulfur', 'photosynthesise': 'photosynthesize', 'travelling': 'traveling', 'kilometres': 'kilometers', 'metres': 'meters', '150 million': 'a hundred and fifty million', '300,000': 'three hundred thousand', '180': 'a hundred and eighty', 'In 1980': 'In nineteen eighty', 'In 2022': 'In twenty twenty-two'}
out = []; marks = {}; prev = 0
for i, L in enumerate(LINES + REST):
    s, x = L[1], L[2]; say = x
    for a, b in SAY.items(): say = say.replace(a, b)
    ph = k.tokenizer.phonemize(say, 'en-us').replace('jˈuːkætən', 'jˌuːkətˈæn').replace('mˈɛɡətənz', 'mˈɛɡətˌʌnz'); a, sr = k.create(ph, voice='am_michael', speed=s, is_phonemes=True); on = np.where(np.abs(a) > .008)[0]
    a = a[max(0, on[0] - int(.02 * sr)):on[-1] + int(.12 * sr)].copy(); n = int(.03 * sr); a[-n:] *= np.linspace(1, 0, n)
    t = L[0] if i < len(LINES) else round(prev + L[0], 2)
    if len(L) > 3 and L[3]: marks[L[3]] = t
    sf.write(f'{R}/assets/voice/{i + 1:02d}.flac', a, sr); prev = t + len(a) / sr
    out.append([t, round(prev, 2), x.replace('...', ',').replace('Yucatan', 'Yucat\u00e1n')]); print(f'{i + 1:2d} {t:6.2f}-{prev:6.2f} {L[3] if len(L) > 3 else "":9s} {x[:60]}')
json.dump(out, open(f'{R}/assets/voice/lines.json', 'w'), indent=1); json.dump(marks, open(f'{R}/assets/voice/marks.json', 'w'), indent=1)
