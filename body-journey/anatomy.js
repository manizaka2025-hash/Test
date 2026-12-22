/* Anatomy data. Units are centimetres in body space:
   x = the traveller's left of the body (+) / right (-), y = up, z = front.
   Point: [x, y, z, radius, tissue, station?]   station: [name, text, real cm from the lips] */

const TISSUE = {
  //          colour    wet  vessels fine  pulse  eff = how much of the radius is really open
  skin:    {c:'#c98a70', wet:.25, ves:.05, fine:.35, wave:0},
  lip:     {c:'#b9524d', wet:.7,  ves:.15, fine:.3, wave:0},
  mouth:   {c:'#cb635c', wet:1,   ves:.25,  fine:.25, wave:0},
  fauces:  {c:'#bd4a46', wet:1,   ves:.4, fine:.3, wave:.01, eff:.8},
  throat:  {c:'#bd4d47', wet:1,   ves:.4,  fine:.45, wave:.012, eff:.85},
  esoph:   {c:'#d98a7c', wet:1,   ves:.6,  fine:.15, wave:.05, eff:.85},
  stomach: {c:'#b94a3a', wet:1.1, ves:.25,  fine:.45, wave:.025},
  plic:    {c:'#cd7a62', wet:.9,  ves:.2, fine:1,   wave:.035, eff:.8},
  ileum:   {c:'#cc8070', wet:.9,  ves:.4, fine:.95, wave:.035, eff:.9},
  colon:   {c:'#cf7a69', wet:1.1, ves:.85,   fine:.1,  wave:.015, eff:.8},
  rectum:  {c:'#cc7468', wet:1.1, ves:1,   fine:.1,  wave:.01, eff:.9},
  larynx:  {c:'#cf7468', wet:1,   ves:.5,  fine:.2,  wave:.01, eff:.8},
  glottis: {c:'#ead3c4', wet:1.1, ves:.12, fine:.05, wave:0, eff:.5},
  trachea: {c:'#dfa291', wet:1,   ves:.7,  fine:.1,  wave:.008},
  bronch:  {c:'#d8907f', wet:1,   ves:.8,  fine:.12, wave:.012},
  alv:     {c:'#dd8579', wet:.8,  ves:1,   fine:.2,  wave:.03, eff:.8},
  naso:    {c:'#c0564f', wet:1,   ves:.45,  fine:.5,  wave:.006},
  nose:    {c:'#c0544e', wet:1.1, ves:.5,  fine:.3,  wave:0, eff:.42},
  nostril: {c:'#b8735c', wet:.35, ves:.1,  fine:.4,  wave:0, eff:.7},
  sinus:   {c:'#dba08d', wet:.9,  ves:.9,  fine:.1,  wave:0},
  ear:     {c:'#dcae98', wet:.7,  ves:.8,  fine:.1,  wave:0},
  duct:    {c:'#d79580', wet:1,   ves:.4,  fine:.15, wave:.02},
  bile:    {c:'#b58a3c', wet:1.2, ves:.35, fine:.4,  wave:.02, eff:.9},
  liver:   {c:'#8f3a2c', wet:1,   ves:.5,  fine:.9,  wave:.01},
  vessel:  {c:'#a81f1f', wet:.9,  ves:.05, fine:.12, wave:.05},
  heart:   {c:'#96201f', wet:1,   ves:.3,  fine:.2,  wave:.06, eff:.85},
  bone:    {c:'#dccbad', wet:.35, ves:.12, fine:.7,  wave:0},
  nerve:   {c:'#b99aa0', wet:.7,  ves:.35, fine:.4,  wave:0},
  brain:   {c:'#8a5a66', wet:.7,  ves:1,   fine:.2,  wave:.01}
};

const TUBES = [
 {id:'colon', parent:'gi', joinEnd:true, up:[0,0,1], capStart:true, open:true, sys:'gut', sign:'Large intestine', pts:[
  [-9,-68,3.2,2.9,'colon'],
  [-9.2,-65,3,3,'colon',['Caecum','The pouch where the large intestine begins. Everything enters from the side, through the ileocaecal valve.',660]],
  [-9.6,-58,1.6,2.6,'colon',['Ascending colon','Climbing up the right side of the belly. Water is drawn back into the blood here, so the liquid thickens.',668]],
  [-9.4,-51.5,.8,2.5,'colon',['Hepatic flexure','A sharp bend tucked under the liver.',678]],
  [-5,-52,5,2.4,'colon',['Transverse colon','Crossing the belly from right to left. The triangular shape comes from three muscle bands pulling the wall.',690]],
  [2,-53.5,6.2,2.3,'colon'],[8,-49,3,2.2,'colon'],
  [10.6,-46,-.6,2.2,'colon',['Splenic flexure','The highest bend, just below the spleen. From here it is downhill.',725]],
  [11,-53,-.6,2,'colon',['Descending colon','Heading down the left side. Trillions of bacteria live along these walls.',735]],
  [10.6,-62,.6,1.9,'colon'],
  [7.5,-67.5,3,1.8,'colon',['Sigmoid colon','An S-shaped curve that stores waste until the rectum is ready.',760]],
  [2.6,-65.5,3,1.8,'colon'],[.2,-68.5,-.6,1.9,'colon'],
  [0,-73,-3.4,2.4,'rectum',['Rectum','The last 12 to 15 cm. Stretch sensors in this wall tell the brain it is time to go.',795]],
  [0,-77.5,-2.6,2,'rectum'],
  [0,-80,-1.6,.75,'rectum',['Anal canal','Two ring muscles guard the exit: one automatic, one you control.',806]],
  [0,-82,-1.6,.95,'skin',['Exit','End of the line, about 8 metres from the lips.',810]]]},

 {id:'gi', up:[0,1,0], sys:'gut', sign:'Stomach', endOn:['colon',[-9.3,-63.5,2.7]], pts:[
  [0,0,12,4.6,'skin',['Lips','The entrance. Mouth wide open, we are about to pass between the front teeth.',0]],
  [0,0,10.6,2.5,'lip'],[0,0,9.8,2.15,'lip'],
  [0,.05,8.4,2.4,'mouth',['Mouth','Teeth grind, saliva starts digesting starch, and the tongue pushes everything toward the back.',2]],
  [0,.05,5.4,2.55,'mouth'],
  [0,0,3.2,2.1,'mouth',['Soft palate and uvula','The hanging uvula and soft palate lift during a swallow to seal off the nose above.',7]],
  [0,-.35,1.9,1.75,'fauces'],
  [0,-1.4,.8,1.7,'throat',['Oropharynx','The main crossroads. Air and food share this space. Up leads to the nose and ears.',9]],
  [0,-3.6,.5,1.6,'throat'],
  [0,-6,.4,1.45,'throat',['Laryngopharynx','The second crossroads. The epiglottis in front folds down to keep food out of the airway.',12]],
  [0,-8.2,-.3,.95,'throat'],
  [0,-10,-.8,.5,'esoph',['Upper oesophageal sphincter','A tight ring that stays shut until you swallow.',16]],
  [0,-12.5,-1,.95,'esoph',['Oesophagus','A muscular tube behind the windpipe. Squeezing waves carry food down in about 8 seconds, even upside down.',20]],
  [.3,-19,-1.6,1,'esoph'],[.2,-27,-1.2,1,'esoph'],
  [1.4,-33.5,.4,.95,'esoph'],
  [2.4,-35.6,1,.55,'esoph',['Lower oesophageal sphincter','The gate to the stomach. When it leaks, you feel heartburn.',40]],
  [4.4,-37.6,1.5,2.6,'stomach'],
  [6.4,-41,2.4,4,'stomach',['Stomach','Acid at pH 1.5 to 3.5 and strong churning. The thick folds, called rugae, flatten as it fills.',46]],
  [5,-45.4,3.8,3.4,'stomach'],
  [1.4,-47.4,4.8,2.3,'stomach',['Antrum','The grinder. Food is crushed to bits of about 2 mm before it may pass.',56]],
  [-1.6,-46.6,4.6,1.4,'stomach'],
  [-2.9,-46.2,4.2,.62,'stomach',['Pylorus','The stomach’s exit valve. It lets out a small squirt at a time.',61]],
  [-4.4,-45.8,3.4,1.5,'plic',['Duodenum','The first 25 cm of small intestine. Acid is neutralised here.',64]],
  [-6.4,-47,2,1.45,'plic'],
  [-6.8,-50,1.4,1.45,'plic',['Papilla of Vater','A small nipple in the wall where bile and pancreatic juice pour in.',70]],
  [-6.4,-54,1.2,1.4,'plic'],[-3,-56.3,1.1,1.4,'plic'],[1.6,-55.4,1.2,1.35,'plic'],
  [3.6,-52.6,2.2,1.35,'plic',['Jejunum','Most nutrients are absorbed here. Ring folds and millions of villi multiply the surface area.',88]],
  [6.6,-53.4,4.6,1.35,'plic'],[7.6,-56.6,5,1.35,'plic'],[4,-58,5.4,1.35,'plic'],[-1,-57.2,5.6,1.3,'plic'],
  [-4.4,-58.8,5.2,1.3,'plic'],[-2.4,-61.4,4.6,1.3,'plic'],[2.6,-61.2,5,1.3,'plic'],[6.8,-61,5,1.25,'plic'],
  [7.4,-64,4.6,1.25,'ileum',['Ileum','The longest stretch of small intestine. Vitamin B12 and bile salts are recovered near its end.',330]],
  [3.4,-64.8,5,1.25,'ileum'],[-1.6,-64,5.2,1.2,'ileum'],[-4.6,-65.6,4.6,1.2,'ileum'],
  [-2.8,-68.2,3.6,1.15,'ileum'],[1.4,-68.8,2.6,1.15,'ileum'],[1.8,-70.8,.8,1.1,'ileum'],[-2.6,-70.4,.2,1.1,'ileum'],
  [-4.8,-66.8,.8,1.05,'ileum'],
  [-6.4,-64.2,1.9,.6,'ileum',['Ileocaecal valve','A one-way lip that stops the large intestine flowing back.',655]],
  [-9.3,-63.5,2.7,.8,'colon']]},

 {id:'fundus', parent:'gi', at:[5.4,-38.8,1.9], up:[0,0,1], stub:true, cap:true, sys:'gut', pts:[
  [0,0,0,3.2,'stomach'],[6.6,-36,.6,3.5,'stomach'],[7.6,-32.6,-.6,3.2,'stomach']]},

 {id:'nose', parent:'gi', at:[0,-1.1,1], up:[0,0,-1], open:true, dest:'nostrils', sys:'air', sign:'Nose and ears', pts:[
  [0,0,0,1.35,'throat'],
  [0,1.4,.2,1.3,'throat'],
  [0,3.6,.5,1.4,'naso',['Nasopharynx','Behind the nose, above the soft palate. The adenoids sit on the back wall. The ear tubes open on each side.',11]],
  [-.45,4.75,1.9,1.35,'naso'],
  [-.95,4.95,3.4,1.75,'nose',['Nasal cavity','Three scroll-shaped turbinates warm, wet and filter each breath. The flat wall is the septum.',14]],
  [-1,5,5.4,1.8,'nose'],
  [-1,4.8,7.6,1.7,'nose'],
  [-1,4.2,9.4,1.35,'nose',['Nasal valve','The narrowest point of the nose.',18]],
  [-1.05,3.3,10.4,.75,'nostril',['Nostril','Short stiff hairs trap dust here. Daylight ahead.',20]],
  [-1.1,2.4,10.8,.8,'skin']]},

 {id:'noseL', parent:'nose', at:[-.05,3.9,.8], up:[0,1,0], mir:-1, open:true, dest:'nostrilL', sys:'air', sign:'Left nostril', pts:[
  [0,0,0,1.2,'naso'],[.5,4.75,1.9,1.35,'naso'],
  [.95,4.95,3.4,1.75,'nose',['Left nasal cavity','The mirror twin. The two sides take turns: one opens while the other rests, swapping every few hours.',14]],
  [1,5,5.4,1.8,'nose'],[1,4.8,7.6,1.7,'nose'],[1,4.2,9.4,1.35,'nose',['Nasal valve','The narrowest point of the nose.',18]],
  [1.05,3.3,10.4,.75,'nostril',['Left nostril','Out into the open air.',20]],[1.1,2.4,10.8,.8,'skin']]},

 {id:'ear', parent:'nose', at:[0,3.8,.65], up:[0,1,0], cap:true, stop:1.9, dest:'ear', sys:'air', sign:'Ear', pts:[
  [0,0,0,.4,'naso'],[-1.6,4,.4,.36,'naso',['Eustachian tube','It opens when you swallow or yawn. That is the pop you feel on a plane.',13]],
  [-3.2,4.9,-.2,.17,'ear'],[-4.6,5.7,-.7,.24,'ear'],
  [-5.6,6.3,-1,.7,'ear',['Middle ear','A tiny air-filled room with the three smallest bones in the body.',16.5]],
  [-6.9,6.4,-1,.75,'ear',['Eardrum','Dead end. The eardrum seals this room from the outer ear canal.',17.5]]]},

 {id:'smell', parent:'nose', at:[-1,5,5.2], up:[0,0,1], cap:true, dest:'smell', sys:'nerve', sign:'Brain, by smell', pts:[
  [0,0,0,.4,'nose'],[-.75,6.3,5.1,.36,'nose',['Olfactory cleft','A stamp-sized patch at the roof of the nose holds millions of smell receptors.',17]],
  [-.7,7.2,5,.13,'bone',['Cribriform plate','A sieve of bone. Only nerve threads pass through these holes, so from here we travel as a nerve signal.',18]],
  [-.7,7.7,5,.14,'bone'],
  [-.7,8.5,4.7,.4,'nerve',['Olfactory bulb','The first stop inside the skull. Smell signals are sorted here.',19]],
  [-.9,8.9,3,.2,'nerve'],[-1.3,9.1,.8,.24,'nerve'],
  [-2.2,9.6,-1.4,1.6,'brain',['Smell and memory areas','Smell reaches the amygdala and hippocampus almost directly, which is why a scent can bring back a memory.',25]],
  [-2.6,10,-3.4,2,'brain']]},

 {id:'sinus', parent:'nose', at:[-1,4.9,6], up:[0,1,0], cap:true, dest:'sinus', sys:'air', sign:'Sinus', pts:[
  [0,0,0,.26,'nose'],[-1.8,5.2,5.9,.24,'nose',['Middle meatus','A slit under the middle turbinate. Several sinuses drain here.',17]],
  [-2.3,5.1,5.8,.2,'sinus'],
  [-3.3,4.6,5.7,1.25,'sinus',['Maxillary sinus','A hollow in the cheekbone. The drain sits near the top, so it blocks easily when you have a cold.',19]],
  [-4.3,4.2,5.5,1.2,'sinus']]},

 {id:'tear', parent:'nose', at:[-1,4.75,7.7], up:[0,0,1], open:true, dest:'eye', sys:'air', sign:'Eye', pts:[
  [0,0,0,.2,'nose'],[-1.75,4.5,7.7,.19,'nose',['Inferior meatus','The hidden outlet of the tear duct. This is why your nose runs when you cry.',18]],
  [-1.95,5.6,7.8,.17,'duct',['Nasolacrimal duct','Climbing against the flow of tears.',19]],
  [-1.9,6.8,8,.17,'duct'],
  [-1.85,7.7,8.2,.3,'duct',['Tear sac','Blinking pumps tears into this little pouch.',20.5]],
  [-2,8.3,8.5,.1,'duct'],[-2.4,8.4,9,.1,'duct',['Tear drain','A pinhole in the corner of the eyelid. You can see yours in a mirror.',21.5]],
  [-2.7,8.4,9.5,.16,'skin']]},

 {id:'spit', parent:'gi', at:[0,.05,5.8], up:[0,1,0], cap:true, dest:'spit', sys:'gland', sign:'Salivary gland', pts:[
  [0,0,0,.3,'mouth'],[-2.4,.35,5.6,.24,'mouth'],
  [-3.3,.5,5.4,.17,'duct',['Parotid duct','It opens inside the cheek beside the upper second molar.',5]],
  [-4.6,.8,4.2,.16,'duct'],[-5.4,.9,2,.17,'duct'],
  [-5.9,.7,.2,.55,'alv',['Parotid gland','The largest salivary gland. Together the glands make about a litre of saliva a day.',11]],
  [-6.1,.2,-1,.6,'alv']]},

 {id:'air', parent:'gi', at:[0,-5.4,.42], up:[0,0,1], cap:true, dest:'lungR', sys:'air', sign:'Lungs', pts:[
  [0,0,0,1,'throat'],
  [0,-6.8,1.35,.95,'larynx',['Epiglottis and larynx','Past the leaf-shaped lid into the voice box. Swallowing would close this door.',13]],
  [0,-8,1.95,.95,'larynx'],
  [0,-8.9,2.1,.95,'glottis',['Vocal cords','Two white bands. They swing apart to breathe and close to vibrate more than 100 times a second when you speak.',15]],
  [0,-9.6,2.1,.9,'larynx'],
  [0,-11,1.9,.95,'trachea',['Trachea','The windpipe. C-shaped cartilage rings hold it open.',17]],
  [0,-16,.9,.95,'trachea'],
  [0,-21,-.2,1,'trachea',['Carina','The windpipe splits in two. The right branch is wider and steeper, so inhaled objects usually go that way.',27]],
  [-1.7,-23.2,-.5,.8,'bronch',['Right main bronchus','Tiny hairs called cilia sweep mucus back up toward the throat.',28]],
  [-3.6,-25.8,-.9,.65,'bronch'],
  [-5.2,-28.6,-1.6,.45,'bronch',['Lower lobe bronchus','The airway forks about 23 times before it ends.',33]],
  [-6.8,-31,-2.2,.28,'bronch',['Bronchioles','No cartilage now, only muscle. These are the tubes that tighten in asthma.',38]],
  [-8,-32.8,-2.5,.13,'bronch'],
  [-8.8,-34,-2.7,.42,'alv',['Alveoli','The end of the airway. Around 480 million tiny sacs pass oxygen into the blood.',42]],
  [-9.5,-34.9,-2.8,.46,'alv']]},

 {id:'lungL', parent:'air', at:[0,-20.6,-.12], up:[0,0,1], cap:true, dest:'lungL', sys:'air', sign:'Left lung', pts:[
  [0,0,0,.75,'trachea'],[1.6,-22.4,-.4,.68,'bronch',['Left main bronchus','Longer, narrower and flatter than the right, because it passes over the heart.',28]],
  [4.2,-24.2,-.9,.6,'bronch'],[6.2,-27,-1.6,.42,'bronch',['Left lower lobe','The left lung has two lobes, not three, to leave room for the heart.',34]],
  [7.6,-29.8,-2.2,.26,'bronch'],[8.6,-31.6,-2.5,.13,'bronch',['Bronchioles','The last branches before the air sacs.',39]],
  [9.2,-32.8,-2.6,.42,'alv',['Left lung alveoli','Each sac is about 0.2 mm wide, wrapped in capillaries.',42]],[9.8,-33.8,-2.7,.45,'alv']]},
 {id:'rul', parent:'air', at:[-1.5,-23,-.48], up:[0,0,1], stub:true, cap:true, sys:'air', pts:[[0,0,0,.45,'bronch'],[-3.4,-22.8,-.3,.42,'bronch'],[-5.4,-20.8,0,.26,'bronch']]},
 {id:'rml', parent:'air', at:[-3.7,-26,-.95], up:[0,0,1], stub:true, cap:true, sys:'air', pts:[[0,0,0,.32,'bronch'],[-4.4,-27.2,.4,.3,'bronch'],[-5.4,-29,2,.18,'bronch']]},
 {id:'rll', parent:'air', at:[-5,-28.3,-1.5], up:[0,0,1], stub:true, cap:true, sys:'air', pts:[[0,0,0,.26,'bronch'],[-4.9,-30,-2.2,.24,'bronch'],[-5,-32.6,-3,.12,'bronch']]},
 {id:'lul', parent:'lungL', at:[4,-24.05,-.86], up:[0,0,1], stub:true, cap:true, sys:'air', pts:[[0,0,0,.4,'bronch'],[5.8,-23.6,-.3,.36,'bronch'],[7.2,-21.4,.2,.2,'bronch']]},

 {id:'blood', parent:'air', at:[-9.3,-34.6,-2.77], up:[0,0,1], cap:true, dest:'blood', sys:'blood', sign:'Brain, by blood', pts:[
  [0,0,0,.09,'alv'],[-9.7,-34.2,-2.2,.07,'vessel',['Lung capillary','Shrink to the size of an oxygen molecule and cross a wall thinner than a thousandth of a millimetre.',42]],
  [-9.2,-33.2,-1.4,.09,'vessel'],[-7,-30.6,-.4,.28,'vessel',['Pulmonary vein','Bright red, oxygen-rich blood on its way to the heart. The discs are red blood cells.',46]],
  [-3.6,-28.4,0,.6,'vessel'],
  [.6,-27.4,-.3,1.7,'heart',['Left atrium','The receiving room of the heart.',56]],
  [2.4,-29,.6,.85,'heart',['Mitral valve','Two flaps that shut to stop blood going backwards. That is the “lub” of the heartbeat.',59]],
  [4.6,-32,1.6,1.6,'heart',['Left ventricle','The strongest chamber. It pumps about 5 litres a minute through the body at rest.',62]],
  [4.4,-33.4,4.4,1.45,'heart'],[2.6,-30.6,5.6,1.2,'heart'],
  [1,-27.2,5,.85,'vessel',['Aortic valve','Three pocket-shaped flaps. Closing makes the “dub”.',67]],
  [-.6,-23,3.6,1.15,'vessel',['Aorta','The body’s largest artery.',72]],
  [.4,-19.2,1.6,1.1,'vessel'],[2,-18.6,.6,.6,'vessel'],
  [2.7,-15.6,.4,.4,'vessel',['Carotid artery','Running up the neck. This is the pulse you feel beside your windpipe.',80]],
  [3.3,-9,.2,.4,'vessel'],[3.4,-3.2,-.4,.45,'vessel'],[3,2.4,-.6,.32,'vessel',['Internal carotid','Entering the skull through a canal of bone.',99]],
  [2.2,6,.2,.3,'vessel'],[1.6,7.6,1.4,.28,'vessel'],
  [1.8,8.8,.8,.28,'vessel',['Circle of Willis','A ring of arteries at the base of the brain. If one side blocks, another can help.',107]],
  [4,9.4,.6,.22,'vessel',['Middle cerebral artery','It feeds the areas for speech, touch and movement.',110]],
  [5.4,10.8,.2,.1,'vessel',['Blood–brain barrier','Oxygen and glucose may pass. Most other things are turned away.',116]],
  [5.2,12.2,-.6,1.7,'brain',['Brain','Arrived. About 86 billion neurons use a fifth of the body’s energy.',118]],[4.6,13.2,-2,2,'brain']]},

 {id:'bile', parent:'gi', at:[-6.75,-49.8,1.42], up:[0,0,1], cap:true, dest:'gall', sys:'gland', sign:'Gallbladder and liver', pts:[
  [0,0,0,.26,'plic'],[-5.4,-49.3,.9,.2,'duct',['Bile duct','Upstream from the papilla. Bile flows down here to break up fat.',71]],
  [-4.4,-47,.3,.26,'bile'],[-4,-43.6,.4,.27,'bile'],
  [-4.8,-42.4,1.2,.17,'bile',['Cystic duct','A twisting side channel with spiral folds.',78]],
  [-5.8,-42.4,2.4,.18,'bile'],
  [-6.8,-43.4,3.8,.95,'bile',['Gallbladder','A small sac that stores and concentrates bile between meals.',82]],[-7.6,-45,5.4,1.25,'bile']]},
 {id:'liver', parent:'bile', at:[-4.02,-43.9,.4], up:[0,0,1], cap:true, dest:'liver', sys:'gland', sign:'Liver', pts:[
  [0,0,0,.24,'bile'],[-4.2,-42,.1,.24,'bile',['Hepatic duct','The way into the liver.',78]],[-5.2,-39.6,.4,.2,'bile'],[-7.4,-37.6,1,.14,'liver'],
  [-9,-36.4,1.4,.45,'liver',['Liver','The body’s chemical plant. It makes bile, stores sugar and clears toxins.',88]],[-10.2,-35.8,1.6,.5,'liver']]},
 {id:'panc', parent:'bile', at:[-5.3,-49.2,.86], up:[0,0,1], cap:true, dest:'panc', sys:'gland', sign:'Pancreas', pts:[
  [0,0,0,.15,'duct'],[-4.2,-49.3,.1,.14,'duct',['Pancreatic duct','Running the length of the gland behind the stomach.',72]],[0,-48,-.6,.14,'duct'],[4.6,-46.2,-1.2,.11,'duct'],
  [7,-45.4,-1.6,.42,'alv',['Pancreas','It makes over a litre of digestive juice a day, and insulin for the blood.',88]],[8,-45,-1.8,.45,'alv']]},
 {id:'appx', parent:'colon', at:[-9.13,-66.1,3.07], up:[0,0,1], cap:true, dest:'appx', sys:'gut', sign:'Appendix', pts:[
  [0,0,0,.4,'colon'],[-6.3,-67.3,2.4,.36,'colon',['Appendix','A blind tube about 9 cm long, packed with immune tissue. If this opening blocks, appendicitis can follow.',664]],
  [-4.9,-69.8,1.9,.3,'colon'],[-5.2,-73.4,1.2,.32,'colon',['Tip of the appendix','Dead end.',672]],[-5.3,-74.2,1,.32,'colon']]}
];

/* Every place you can travel to. `tube` is the last passage; the way there follows its parents. */
const DEST = [
 {id:'gut', tube:'colon', name:'Stomach and intestines', where:'Lips to exit', g:'Food route'},
 {id:'appx', tube:'appx', name:'Appendix', where:'Side pocket off the caecum', g:'Food route'},
 {id:'spit', tube:'spit', name:'Salivary gland', where:'Through the cheek', g:'Glands'},
 {id:'gall', tube:'bile', name:'Gallbladder', where:'Up the bile duct', g:'Glands'},
 {id:'liver', tube:'liver', name:'Liver', where:'Past the gallbladder turn', g:'Glands'},
 {id:'panc', tube:'panc', name:'Pancreas', where:'Behind the stomach', g:'Glands'},
 {id:'nostrils', tube:'nose', name:'Right nostril', where:'Up behind the palate', g:'Air route'},
 {id:'nostrilL', tube:'noseL', name:'Left nostril', where:'Other side of the septum', g:'Air route'},
 {id:'lungR', tube:'air', name:'Right lung', where:'Past the vocal cords', g:'Air route'},
 {id:'lungL', tube:'lungL', name:'Left lung', where:'Left at the carina', g:'Air route'},
 {id:'sinus', tube:'sinus', name:'Cheek sinus', where:'Under the middle turbinate', g:'Hidden side doors'},
 {id:'ear', tube:'ear', name:'Middle ear', where:'Up the Eustachian tube', g:'Hidden side doors'},
 {id:'eye', tube:'tear', name:'Corner of the eye', where:'Up the tear duct', g:'Hidden side doors'},
 {id:'smell', tube:'smell', name:'Brain, by smell', where:'Nerve threads through the skull', g:'To the brain'},
 {id:'blood', tube:'blood', name:'Brain, by blood', where:'Lung, heart, carotid artery', g:'To the brain'}
];
