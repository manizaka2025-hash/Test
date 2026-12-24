"""TABUK - screenplay: cast, pronunciation and lines, grouped by scene.
Prophet Muhammad (pbuh) is never voiced: his words are only reported by the narrator."""

# voice blend, speed, accent, pitch (semitones), room
CAST = {
 "N":  dict(v={"bm_george":1.0},                speed=.93, acc="gb", room="dry"),    # narrator, British
 "H":  dict(v={"bf_emma":1.0},                  speed=.95, acc="gb", room="dry"),    # historian (maps/politics), British f.
 "Q":  dict(v={"bm_lewis":.6,"am_onyx":.4},     speed=.80, acc="gb", room="hall"),   # Qur'an meanings, deep & slow
 "T":  dict(v={"hm_omega":.7,"im_nicola":.3},   speed=1.0, acc="ar", room="street"), # Nabataean trader
 "Y1": dict(v={"am_echo":.6,"am_adam":.4},      speed=.98, acc="us", room="room"),   # excuse-maker, American, smug
 "Y2": dict(v={"am_puck":1.0},                  speed=1.0, acc="us", room="room"),   # second excuse-maker
 "R":  dict(v={"bm_fable":.7,"hm_psi":.3},      speed=.88, acc="ar", room="hall"),   # reader of Companions' reports
 "K":  dict(v={"am_michael":.6,"em_alex":.4},   speed=.88, acc="ar", room="room"),   # Ka'b's own account (read)
 "C":  dict(v={"am_fenrir":1.0},                speed=.86, acc="ar", room="mountain"), # caller on Mount Sal'
}

NAMES = {
 "Tabuk":"tabˈuːk","Madinah":"madˈiːna","Heraclius":"hˌɛɹəklˈIəs","Al-Hijr":"al hˈɪʤəɹ","Thamud":"θamˈuːd",
 "Abu Khaythamah":"ˈabuː kˈAθama","Ka'b ibn Malik":"kˈaːb ˈɪbən mˈaːlɪk","Ka'b":"kˈaːb","Umar":"ˈuːmaː",
 "Uthman":"uːθmˈaːn","Abu Bakr":"ˈabuː bˈakəɹ","Lakhm":"lˈakəm","Judham":"ʤuðˈaːm","Balqa":"balkˈaː",
 "Jaysh al-Usrah":"ʤˈAʃ al ˈʊsɹa","Aylah":"ˈAla","Jarba":"ʤˈaːbaː","Adhruh":"ˈaðɹuː","Mu'adh":"muːˈaːð",
 "Hijrah":"hˈɪʤɹa","Muhammad":"muhˈamad","Allah":"alˈɑː","Abu Aqil":"ˈabuː akˈiːl",
}

# scene: (id, lead-in s, tail s, [(line id, speaker, text, gap after s)])
SCENES = [
("open", 3.0, 6.5, [
 ("o1","N","In the ninth year after the Hijrah, in a season of merciless heat, thirty thousand people walked into the desert.",.7),
 ("o2","N","They were marching to face the greatest empire on earth.",.8),
 ("o3","N","The battle never came. And still, it tested them like nothing before it.",.3)]),
("market", 1.6, 1.0, [
 ("m1","N","Madinah. Traders arrive from the north, carrying oil, and flour, and a warning.",.5),
 ("m2","T","The Romans are gathering! Heraclius has paid his soldiers a full year in advance.",.35),
 ("m3","T","Lakhm and Judham ride with him. And their front line, is already at Balqa!",.4)]),
("map", 1.2, 1.2, [
 ("p1","H","Rome had just defeated Persia. Now its shadow was falling across Arabia.",.5),
 ("p2","N","The Prophet Muhammad, peace be upon him, would not wait for that storm to reach Madinah. He would march out to meet it.",.5),
 ("p3","H","Nearly seven hundred kilometres north, across open desert, to a place called Tabuk.",.3)]),
("harvest", 1.4, 1.4, [
 ("h1","N","The timing could not have been harder. The land was in drought. And in the palm groves, the dates had just begun to ripen. A year of food, hanging in the shade.",.6),
 ("h2","N","He usually kept his destination hidden. This time, he told the people plainly, so they could prepare.",.6),
 ("h3","N","They would be remembered as Jaysh al-Usrah. The Army of Hardship.",.3)]),
("giving", 1.4, 1.6, [
 ("g1","N","He called on them to give. Umar brought half of everything he owned, certain that today he would outdo Abu Bakr.",.5),
 ("g2","N","Then Abu Bakr came, with all of it. What did you leave for your family? he was asked.",.7),
 ("g3","R","I left them Allah, and His Messenger.",1.1),
 ("g4","N","Uthman came with a thousand gold coins.",1.3),
 ("g5","N","And one poor man, Abu Aqil, brought a small measure of dates. It was half of all he had.",.3)]),
("excuses", 1.2, 1.8, [
 ("e1","N","But in the cool of shaded rooms, others were finding reasons to stay.",.5),
 ("e2","Y1","March? Now? Do not go out in this heat.",.35),
 ("e3","Y2","Let them go. We will be right here, in the shade.",.9),
 ("e4","Q","Say: the fire of Hell is far hotter. If only they could understand.",1.1),
 ("e5","N","And then there were those who came with nothing, asking only for something to ride. There was nothing left to give them.",.6),
 ("e6","Q","They turned back, their eyes overflowing with tears, grieved that they had nothing to spend.",.3)]),
("march", 2.6, 1.4, [
 ("a1","N","And so they set out. Men took turns on a single camel. The rest of the way, they walked.",1.6),
 ("a2","N","Behind them, Abu Khaythamah came home to his garden. Cool shade. Cold water. A meal, prepared.",.6),
 ("a3","R","The Messenger of Allah is out in the sun and the burning wind. And I am in the shade? This is not fair.",.8),
 ("a4","N","He saddled his camel, and rode out alone. Days later, the army saw a lone rider shimmering in the haze. Be Abu Khaythamah, said the Prophet. And it was.",.3)]),
("hijr", 1.8, 1.8, [
 ("j1","N","The road passed through Al-Hijr. The carved, silent homes of Thamud, a people long destroyed.",.7),
 ("j2","N","Do not enter these dwellings, he told them, unless you are weeping. He covered his head, and quickened his pace, until the valley was behind them.",.3)]),
("rain", 1.2, 3.2, [
 ("r1","N","Then the water ran out.",.8),
 ("r2","R","We were struck by such thirst, we thought our necks would break.",.8),
 ("r3","N","The Prophet raised his hands to the sky, and prayed. He had not lowered them, before the clouds gathered.",1.2),
 ("r4","N","And it rained.",.3)]),
("spring", 1.6, 1.8, [
 ("s1","N","At last, Tabuk. Its spring was a trickle, no wider than a shoelace.",.6),
 ("s2","N","He washed his face and hands in a little of its water, and it was poured back. And the spring came rushing.",.9),
 ("s3","N","Mu'adh, he said, if you live long enough, you will see this place filled with gardens.",.3)]),
("horizon", 1.6, 1.4, [
 ("z1","N","They waited for the army of Rome. Ten days. Twenty. The horizon stayed empty.",.9),
 ("z2","H","There was no battle at Tabuk. Instead, the leaders of the border towns came to him. Aylah. Jarba. Adhruh. And they made peace.",.3)]),
("return", 1.6, 1.4, [
 ("t1","N","Then the army turned for home. And as Madinah drew near, he told them of those who had longed to come, and could not.",.6),
 ("t2","N","You did not cross a single valley, but they were with you. They were held back by a genuine excuse.",.8),
 ("t3","N","And the children ran out to the hills to welcome them.",.3)]),
("kaab", 1.8, 1.6, [
 ("k1","N","Now came the ones who had stayed behind. Some eighty men, with some eighty excuses. One man told the truth. His name was Ka'b ibn Malik.",.6),
 ("k2","K","By Allah, I had no excuse. I had never been stronger, or wealthier, than when I stayed behind.",.7),
 ("k3","N","For fifty nights, he and two others waited for God's judgement. No one spoke to them. No one returned a greeting.",.6),
 ("k4","K","The earth itself had changed. It was no longer the earth I knew.",.9),
 ("k5","Q","The earth, for all its vastness, closed in upon them.",.3)]),
("dawn", 2.0, 2.0, [
 ("d1","N","Then, at dawn, after the fiftieth night, a voice from the top of the mountain.",.6),
 ("d2","C","O Ka'b ibn Malik! Rejoice!",1.5),
 ("d3","K","I fell down in prostration. I knew that relief had come.",.7),
 ("d4","N","The Prophet's face was shining with joy, like a piece of the moon. Rejoice, he said, in the best day you have seen since your mother gave birth to you.",.3)]),
("close", 2.0, 9.0, [
 ("c1","N","Tabuk was the last expedition he ever led. An army marched to meet an empire, and met itself instead. In the heat. In the shade. In the truth.",1.0),
 ("c2","Q","O you who believe. Be mindful of Allah, and be with those who are truthful.",.3)]),
]
