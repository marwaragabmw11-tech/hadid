/* مكتبة الحفظ المصوّرة — العمل بدون إنترنت.
   يحفظ صفحات المكتبة وملفاتها والخطوط على الجهاز عند أول زيارة،
   ويحفظ أداة الفحص التجريبي ونموذجه بعد أول استعمال (hadid-model).
   ويحفظ تلاوة كل آية تُسمع (أو تُنزَّل) من EveryAyah لتعمل لاحقًا بلا اتصال.
   قائمة الملفات تُحدَّث تلقائيًا بالأمر:  python3 tools/build_offline.py */
'use strict';
const FILES=/*FILES*/{
  "index.html":"e1f038b5a7",
  "offline.js":"7ba62c8423",
  "kitab-plus.js":"817c3839c9",
  "tajweed-engine.js":"81c1a86880",
  "anim/lib.js":"53cdffeac6",
  "manifest.webmanifest":"ef1b0a949a",
  "abasa.html":"13c3972c6b",
  "adiyat.html":"60f68eb531",
  "ahqaf.html":"81808d5f8d",
  "ahzab.html":"d7ca73511a",
  "ala.html":"aab3015931",
  "alaq.html":"a4016a9eef",
  "anam.html":"905c55b5a0",
  "anbiya.html":"c42e993546",
  "anfal.html":"121281a74a",
  "ankabut.html":"d281a21705",
  "araf.html":"9bc8693bba",
  "asr.html":"392ef13e20",
  "balad.html":"d3602505e8",
  "baqarah.html":"120c4a8917",
  "baqarah2.html":"97d56b5f46",
  "bayyina.html":"9e10fca2a9",
  "buruj.html":"502d80562a",
  "dhariyat.html":"43ccffc7c5",
  "duha.html":"628dd1b26a",
  "dukhan.html":"d5e59a7227",
  "fajr.html":"99c9437718",
  "falaq.html":"5a62a56c29",
  "fath.html":"f72b5925fb",
  "fatir.html":"500e12003f",
  "fil.html":"a22ae31aaf",
  "furqan.html":"dfb4729f07",
  "fussilat.html":"8bbd6f9929",
  "ghafir.html":"074b8797c5",
  "ghashiya.html":"9946e53807",
  "hajj.html":"685d462fe2",
  "haqqa.html":"64725796f7",
  "hashr.html":"cad6a30f14",
  "hijr.html":"8b4781a8ef",
  "hud.html":"8c0774ba6f",
  "hujurat.html":"29ed494cb3",
  "humaza.html":"5916cb6562",
  "ibrahim.html":"74a0750cdd",
  "ikhlas.html":"65621b62fd",
  "imran.html":"1794c8ea7e",
  "infitar.html":"287546f6d1",
  "insan.html":"3e41002638",
  "inshiqaq.html":"5ce96c21a5",
  "isra.html":"ad6bdf91f6",
  "jathiya.html":"697ba17b5a",
  "jinn.html":"45cf63ed9d",
  "jumua.html":"107b1dff99",
  "juz1.html":"de765ea835",
  "juz1full.html":"d5d3577b1d",
  "kafirun.html":"02d99a99b7",
  "kahf.html":"b4f03cc25a",
  "kawthar.html":"128f894da4",
  "layl.html":"2b448f34ef",
  "luqman.html":"d066b869d5",
  "maarij.html":"bdced7d372",
  "maidah.html":"b2165e40d1",
  "maryam.html":"d915d54098",
  "masad.html":"740b8ba4a2",
  "maun.html":"8949369db9",
  "muddathir.html":"939498b669",
  "muhammad.html":"bed057551f",
  "mujadila.html":"22d90a224c",
  "mulk.html":"ca219449fb",
  "muminun.html":"06fbfb3d26",
  "mumtahana.html":"311b1dec62",
  "munafiqun.html":"847e1ff4fd",
  "mursalat.html":"90d99a8bc7",
  "mushaf-icon.svg":"c1b1d7235d",
  "mushaf.html":"7829448bfe",
  "mutaffifin.html":"50e6250daa",
  "muzzammil.html":"54e1631bc7",
  "naba.html":"deae60fb24",
  "nahl.html":"8f9a7edf3e",
  "najm.html":"52af55be07",
  "naml.html":"d69b15fa99",
  "nas.html":"c84f3a7496",
  "nasr.html":"78c42318e7",
  "naziat.html":"4dc51ff579",
  "nisa.html":"aa1d1ffe08",
  "nuh.html":"36c8f6c834",
  "nur.html":"39c6d177d7",
  "qadr.html":"486cbeec13",
  "qaf.html":"de17ef26bd",
  "qalam.html":"2c84ae087c",
  "qamar.html":"06eee987bd",
  "qaria.html":"61ad65ab79",
  "qasas.html":"fe502186a1",
  "qiyama.html":"4cb90433ad",
  "quraysh.html":"626eacbd59",
  "raad.html":"79ebb70d30",
  "rahman.html":"7c03fd21d1",
  "rum.html":"8a55f12023",
  "saba.html":"9d37d07819",
  "sad.html":"8ff316c874",
  "saff.html":"cc170bd902",
  "saffat.html":"ed554374c6",
  "sajda.html":"e76211440e",
  "shams.html":"abe4de7d7d",
  "sharh.html":"59ad07b3e6",
  "shuara.html":"e135727715",
  "shura.html":"96dc18ed25",
  "surat-al-hadid.html":"f2710fa3b1",
  "taghabun.html":"4c0a0e1d15",
  "taha.html":"62ba1f400b",
  "tahrim.html":"55abf3acda",
  "tajweed.html":"297d319161",
  "takathur.html":"454f37a271",
  "takwir.html":"be14f5cc30",
  "talaq.html":"f18e89ae4e",
  "tariq.html":"b06e497cd8",
  "tawba.html":"65a4e7465e",
  "tin.html":"56c3d566db",
  "tur.html":"81511883ae",
  "voice-check.js":"267a8d719d",
  "waqia.html":"957ce71bbd",
  "yasin.html":"1920d52945",
  "yunus.html":"c2ffb9e579",
  "yusuf.html":"1f9cd67302",
  "zalzala.html":"a31453ec60",
  "zukhruf.html":"acda0bb949",
  "zumar.html":"54a7049565",
  "anim/100.js":"a968da5f29",
  "anim/101.js":"a8c6dfed12",
  "anim/102.js":"4f7e0d23ef",
  "anim/103.js":"b8ea5aeb47",
  "anim/104.js":"1e03da07d0",
  "anim/105.js":"25dfffea2e",
  "anim/106.js":"79ef749268",
  "anim/107.js":"50f761fe7d",
  "anim/108.js":"40ac469da4",
  "anim/109.js":"917e86f501",
  "anim/110.js":"21dd4202a1",
  "anim/111.js":"5b5afc6ac8",
  "anim/112.js":"1fad894d1d",
  "anim/113.js":"cbd4e4dfc6",
  "anim/114.js":"ac6c4663a4",
  "anim/5.js":"42f3d1d18c",
  "anim/78.js":"0367017ec5",
  "anim/79.js":"14cbc4689d",
  "anim/80.js":"49e66340a2",
  "anim/81.js":"f2ffdc66ce",
  "anim/82.js":"5eb5deb794",
  "anim/83.js":"c0ad1f01d0",
  "anim/84.js":"7263d51070",
  "anim/85.js":"7af04673a5",
  "anim/86.js":"4dc36f720c",
  "anim/87.js":"9facefa962",
  "anim/88.js":"d46ad843d7",
  "anim/89.js":"01d82d7324",
  "anim/90.js":"af2bd8c41b",
  "anim/91.js":"2269c17ba0",
  "anim/92.js":"754075e59a",
  "anim/93.js":"55ac22d896",
  "anim/94.js":"232f705d3e",
  "anim/95.js":"dba75ef5e4",
  "anim/96.js":"a651ffce8c",
  "anim/97.js":"b16e27c4b9",
  "anim/98.js":"57cfe18186",
  "anim/99.js":"4af9069628",
  "basari/index.html":"0c6a91036a",
  "basari/data/index.json":"fd76985cc9",
  "basari/data/s1.json":"38b0a39be4",
  "basari/data/s10.json":"6e7fcb33de",
  "basari/data/s100.json":"5dedc9a119",
  "basari/data/s101.json":"558e0ccfd5",
  "basari/data/s102.json":"eb90dccc9a",
  "basari/data/s103.json":"8829429ac4",
  "basari/data/s104.json":"4c6deb0f68",
  "basari/data/s105.json":"a30b68c561",
  "basari/data/s106.json":"14e6f5d768",
  "basari/data/s107.json":"2d08af871d",
  "basari/data/s108.json":"b175b2ff09",
  "basari/data/s109.json":"dd3bf50b85",
  "basari/data/s11.json":"e79bc3209f",
  "basari/data/s110.json":"37e25a9e6e",
  "basari/data/s111.json":"1adff3fbb0",
  "basari/data/s112.json":"105b66c447",
  "basari/data/s113.json":"7a25d454c8",
  "basari/data/s114.json":"3a7a401bdb",
  "basari/data/s12.json":"2b687b1e2d",
  "basari/data/s13.json":"82f581e8a3",
  "basari/data/s14.json":"6ad7a92ce0",
  "basari/data/s15.json":"13f63c7c91",
  "basari/data/s16.json":"9cf58322dd",
  "basari/data/s17.json":"594ea82e0c",
  "basari/data/s18.json":"7d31d0a661",
  "basari/data/s19.json":"220a64638a",
  "basari/data/s2.json":"f5d379836d",
  "basari/data/s20.json":"1b6a144aad",
  "basari/data/s21.json":"973b787a4f",
  "basari/data/s22.json":"deef64a0f5",
  "basari/data/s23.json":"8c857d0d0b",
  "basari/data/s24.json":"004b46dcf0",
  "basari/data/s25.json":"18fafef66b",
  "basari/data/s26.json":"09171192cd",
  "basari/data/s27.json":"c54f37b7de",
  "basari/data/s28.json":"ddc7b9094f",
  "basari/data/s29.json":"32327939e0",
  "basari/data/s3.json":"5d44ea80d3",
  "basari/data/s30.json":"2eac45c154",
  "basari/data/s31.json":"f0383f0f4e",
  "basari/data/s32.json":"4bc55c119f",
  "basari/data/s33.json":"82418412c4",
  "basari/data/s34.json":"e591ca6df8",
  "basari/data/s35.json":"d0bb07acd0",
  "basari/data/s36.json":"6b7a29e7e2",
  "basari/data/s37.json":"b274c6f797",
  "basari/data/s38.json":"fcaf74e3d8",
  "basari/data/s39.json":"0dc87043b2",
  "basari/data/s4.json":"64af298703",
  "basari/data/s40.json":"6a3b5da887",
  "basari/data/s41.json":"25458c487a",
  "basari/data/s42.json":"6cae383827",
  "basari/data/s43.json":"6db61049cc",
  "basari/data/s44.json":"b745d899b6",
  "basari/data/s45.json":"123cf3a63a",
  "basari/data/s46.json":"ddb3cf550c",
  "basari/data/s47.json":"39e1a0c42d",
  "basari/data/s48.json":"26df109ce0",
  "basari/data/s49.json":"40a5133485",
  "basari/data/s5.json":"891aa97ce6",
  "basari/data/s50.json":"874e6742a8",
  "basari/data/s51.json":"43fad1874b",
  "basari/data/s52.json":"0e24f061d0",
  "basari/data/s53.json":"053f86c4ed",
  "basari/data/s54.json":"34d68e8c4d",
  "basari/data/s55.json":"f161ffbfe8",
  "basari/data/s56.json":"296a26db41",
  "basari/data/s57.json":"7f4a035cba",
  "basari/data/s58.json":"80295d8015",
  "basari/data/s59.json":"af72fe7d23",
  "basari/data/s6.json":"07e309c0f2",
  "basari/data/s60.json":"1dbd004b87",
  "basari/data/s61.json":"f8adfdc672",
  "basari/data/s62.json":"f37c30ee86",
  "basari/data/s63.json":"a69075db5f",
  "basari/data/s64.json":"3740970752",
  "basari/data/s65.json":"0ea8a8681d",
  "basari/data/s66.json":"47ad7bec33",
  "basari/data/s67.json":"875c0302f1",
  "basari/data/s68.json":"bf8498fd7a",
  "basari/data/s69.json":"f451a8e126",
  "basari/data/s7.json":"adf4c9889b",
  "basari/data/s70.json":"a3b768de71",
  "basari/data/s71.json":"9223f67396",
  "basari/data/s72.json":"04d57bf582",
  "basari/data/s73.json":"36f835c675",
  "basari/data/s74.json":"fd96c99842",
  "basari/data/s75.json":"b56b3a39eb",
  "basari/data/s76.json":"b2b86eaf58",
  "basari/data/s77.json":"2a3499bbb2",
  "basari/data/s78.json":"9fa2b69dbb",
  "basari/data/s79.json":"a05858848f",
  "basari/data/s8.json":"da4f7bca83",
  "basari/data/s80.json":"0ded5420bc",
  "basari/data/s81.json":"2047e554f6",
  "basari/data/s82.json":"65075a4a7c",
  "basari/data/s83.json":"c6835934e4",
  "basari/data/s84.json":"f2511fb183",
  "basari/data/s85.json":"20db918335",
  "basari/data/s86.json":"75e8c28b52",
  "basari/data/s87.json":"cb30472442",
  "basari/data/s88.json":"4fa1035473",
  "basari/data/s89.json":"056ee4b97a",
  "basari/data/s9.json":"c14221fadd",
  "basari/data/s90.json":"457c4400c5",
  "basari/data/s91.json":"772b8964c1",
  "basari/data/s92.json":"67672eb8ad",
  "basari/data/s93.json":"6f7873174c",
  "basari/data/s94.json":"87e95dd9e6",
  "basari/data/s95.json":"bb18333298",
  "basari/data/s96.json":"d5660c46c9",
  "basari/data/s97.json":"b81f2afd0c",
  "basari/data/s98.json":"90c84fd99e",
  "basari/data/s99.json":"98c5a37168",
  "icons/icon-192.png":"4d898d0fa8",
  "icons/icon-512.png":"1fc2fb32f4",
  "mushaf/bsml.woff":"f497e4c431",
  "mushaf/index.json":"1bb934b84a",
  "mushaf/asbab/index.json":"165f737071",
  "muyassar/1.json":"67712876ce",
  "muyassar/10.json":"569fed710a",
  "muyassar/100.json":"7999d58ae0",
  "muyassar/101.json":"4efe6523df",
  "muyassar/102.json":"df1bc832fe",
  "muyassar/103.json":"56ec3837e6",
  "muyassar/104.json":"0a395e8556",
  "muyassar/105.json":"397999cb7a",
  "muyassar/106.json":"f3082433f7",
  "muyassar/107.json":"a794fe446e",
  "muyassar/108.json":"a138fb0dbb",
  "muyassar/109.json":"4e506c297c",
  "muyassar/11.json":"1b6a8ac7f7",
  "muyassar/110.json":"dd2498f5a1",
  "muyassar/111.json":"148537e07d",
  "muyassar/112.json":"2c96bc2175",
  "muyassar/113.json":"19751d25e4",
  "muyassar/114.json":"cfaa9230f2",
  "muyassar/12.json":"faebfc3d39",
  "muyassar/13.json":"c4a7ee896f",
  "muyassar/14.json":"41859db6d6",
  "muyassar/15.json":"b5cbf3d96b",
  "muyassar/16.json":"43bc512b94",
  "muyassar/17.json":"7f0d185c06",
  "muyassar/18.json":"6ba5199831",
  "muyassar/19.json":"32c2c502fd",
  "muyassar/2.json":"fc614c1e47",
  "muyassar/20.json":"d2d355db54",
  "muyassar/21.json":"78131ee3dd",
  "muyassar/22.json":"f51119eafa",
  "muyassar/23.json":"01e69c3f67",
  "muyassar/24.json":"bec7bfbd56",
  "muyassar/25.json":"24263638f2",
  "muyassar/26.json":"bccc2f0127",
  "muyassar/27.json":"7fd903f324",
  "muyassar/28.json":"033fcc2a76",
  "muyassar/29.json":"5b64a72c42",
  "muyassar/3.json":"414d26006b",
  "muyassar/30.json":"e05f5eca89",
  "muyassar/31.json":"b623fba04b",
  "muyassar/32.json":"83eccd288e",
  "muyassar/33.json":"d622e449e1",
  "muyassar/34.json":"3556d91415",
  "muyassar/35.json":"29f76be40d",
  "muyassar/36.json":"b65dc13b02",
  "muyassar/37.json":"8d58371249",
  "muyassar/38.json":"e8b9b18217",
  "muyassar/39.json":"dd5ff55e46",
  "muyassar/4.json":"42073f4ffc",
  "muyassar/40.json":"d9a3dd1f64",
  "muyassar/41.json":"3e38d57425",
  "muyassar/42.json":"c3063aa002",
  "muyassar/43.json":"b341a62d21",
  "muyassar/44.json":"8baa1596af",
  "muyassar/45.json":"c07aa66f2a",
  "muyassar/46.json":"157d980d3e",
  "muyassar/47.json":"57b9a14bae",
  "muyassar/48.json":"bcac6efe37",
  "muyassar/49.json":"4379bcf26a",
  "muyassar/5.json":"08598464a4",
  "muyassar/50.json":"3a21f8156e",
  "muyassar/51.json":"7a33e94cdb",
  "muyassar/52.json":"5b85579e73",
  "muyassar/53.json":"5ea1df7475",
  "muyassar/54.json":"d8cac83598",
  "muyassar/55.json":"5ccfeea894",
  "muyassar/56.json":"5754e1e980",
  "muyassar/57.json":"c47fabf753",
  "muyassar/58.json":"a8ce503bfd",
  "muyassar/59.json":"bdf4d7f1a3",
  "muyassar/6.json":"81adc92d41",
  "muyassar/60.json":"06a71324fa",
  "muyassar/61.json":"a3b540bf4d",
  "muyassar/62.json":"3a0d50b203",
  "muyassar/63.json":"59ad2b03a0",
  "muyassar/64.json":"c12ffbbda9",
  "muyassar/65.json":"f52a85de69",
  "muyassar/66.json":"ee842a5775",
  "muyassar/67.json":"3b7c47b781",
  "muyassar/68.json":"ffbc18e375",
  "muyassar/69.json":"fb1aac1f25",
  "muyassar/7.json":"919c9cfac7",
  "muyassar/70.json":"a9b6b45bea",
  "muyassar/71.json":"244869d5f2",
  "muyassar/72.json":"1bdb4dacf4",
  "muyassar/73.json":"17a1cc953b",
  "muyassar/74.json":"e7ada7986f",
  "muyassar/75.json":"cc73b474e0",
  "muyassar/76.json":"2e01ec1534",
  "muyassar/77.json":"e133610789",
  "muyassar/78.json":"0d94e764d1",
  "muyassar/79.json":"30c785deb7",
  "muyassar/8.json":"df4a4587ec",
  "muyassar/80.json":"670b2a1ed9",
  "muyassar/81.json":"c1cec25905",
  "muyassar/82.json":"c9a87fd1e4",
  "muyassar/83.json":"b67a4ce0bb",
  "muyassar/84.json":"716e196149",
  "muyassar/85.json":"f8c57ca968",
  "muyassar/86.json":"39073910b7",
  "muyassar/87.json":"21db19879b",
  "muyassar/88.json":"f324692996",
  "muyassar/89.json":"0d4bdea022",
  "muyassar/9.json":"eab9cefc4d",
  "muyassar/90.json":"37444c9a90",
  "muyassar/91.json":"92c6eb1bf2",
  "muyassar/92.json":"f690553c69",
  "muyassar/93.json":"3bd764109d",
  "muyassar/94.json":"1eb107d9c5",
  "muyassar/95.json":"4f3b9d3439",
  "muyassar/96.json":"a1e9754aac",
  "muyassar/97.json":"ef9942984e",
  "muyassar/98.json":"b74c36dfa3",
  "muyassar/99.json":"f05fe95082"
}/*END*/;
const C_FILES='hadid-files',C_FONTS='hadid-fonts',C_AUDIO='hadid-audio',C_MODEL='hadid-model',META='__hadid_meta__';
const FONT_CSS='https://fonts.googleapis.com/css2?family=Amiri+Quran&family=Noto+Naskh+Arabic:wght@400;600;700&family=Reem+Kufi:wght@500;700&display=swap';
const AUDIO_MAX=6000;
let noCors=false;
const base=self.registration.scope;
const abs=f=>new URL(f,base).href;

async function tell(msg){const cs=await self.clients.matchAll({includeUncontrolled:true,type:'window'});cs.forEach(c=>c.postMessage(msg))}

async function cacheFonts(){
  try{
    const c=await caches.open(C_FONTS);
    const r=await fetch(FONT_CSS,{mode:'cors'});if(!r.ok)return;
    const css=await r.clone().text();await c.put(FONT_CSS,r);
    const urls=[...new Set((css.match(/url\((https:[^)]+)\)/g)||[]).map(u=>u.slice(4,-1)))];
    await Promise.all(urls.map(async u=>{if(await c.match(u))return;try{const f=await fetch(u,{mode:'cors'});if(f.ok)await c.put(u,f)}catch(e){}}));
  }catch(e){}
}

async function sha10(buf){try{const h=await crypto.subtle.digest('SHA-1',buf);return [...new Uint8Array(h)].map(x=>x.toString(16).padStart(2,'0')).join('').slice(0,10)}catch(e){return ''}}
let SYNCING=null;
function syncFiles(){if(!SYNCING)SYNCING=doSync().finally(()=>{SYNCING=null});return SYNCING}
async function doSync(){
  const c=await caches.open(C_FILES);
  let old={};try{const m=await c.match(META);if(m)old=await m.json()}catch(e){}
  const list=Object.keys(FILES),total=list.length;let done=0,failed=0;
  const todo=[];
  for(const f of list){if(old[f]===FILES[f]&&await c.match(abs(f)))done++;else todo.push(f)}
  tell({type:'hadid-progress',done,total});
  const next={};for(const f of list)if(old[f]===FILES[f])next[f]=FILES[f];
  let k=0;
  async function worker(){
    while(k<todo.length){const f=todo[k++];
      try{const r=await fetch(abs(f),{cache:'reload'});
        if(r.ok){ // نتأكد أن النسخة الواصلة هي الجديدة فعلًا؛ وإلا تُعاد المحاولة في الزيارة القادمة
          const buf=await r.arrayBuffer();await c.put(abs(f),new Response(buf,{status:200,headers:r.headers}));
          if(await sha10(buf)===FILES[f])next[f]=FILES[f];else failed++}
        else failed++}catch(e){failed++}
      done++;if(done%8===0||done===total)tell({type:'hadid-progress',done,total})}
  }
  await Promise.all([worker(),worker(),worker(),worker()]);
  // حذف الملفات التي لم تعد في المكتبة
  for(const f of Object.keys(old))if(!(f in FILES))await c.delete(abs(f));
  await c.put(META,new Response(JSON.stringify(next),{headers:{'Content-Type':'application/json'}}));
  tell({type:failed?'hadid-partial':'hadid-ready',done:total-failed,total});
}

// التثبيت فوري: لا ننتظر حفظ المكتبة كلها، فيتولّى الإصدار الجديد الصفحات حالًا،
// ثم يُحفظ ما تغيّر في الخلفية (وتطلبه الصفحات أيضًا برسالة hadid-status)
self.addEventListener('install',e=>{self.skipWaiting()});
self.addEventListener('activate',e=>{e.waitUntil(self.clients.claim().then(()=>{syncFiles();cacheFonts()}))});

async function trimAudio(c){const ks=await c.keys();if(ks.length>AUDIO_MAX)for(const k of ks.slice(0,ks.length-AUDIO_MAX))await c.delete(k)}

// تلاوة آية من EveryAyah: من الجهاز إن كانت محفوظة، وإلا تُجلب وتُحفظ
async function audio(req){
  const url=req.url.split('#')[0],c=await caches.open(C_AUDIO);
  const hit=await c.match(url);if(hit)return hit;
  if(!noCors)try{const r=await fetch(url,{mode:'cors'});if(r.ok){c.put(url,r.clone()).then(()=>trimAudio(c));return r}}catch(e){if(navigator.onLine)noCors=true}
  return fetch(req);
}

// الخطوط: من الجهاز أولًا
async function font(req){
  const c=await caches.open(C_FONTS);const hit=await c.match(req.url);if(hit)return hit;
  const r=await fetch(req);if(r.ok||r.type==='opaque')c.put(req.url,r.clone());return r;
}

// أداة الفحص التجريبي (onnxruntime-web): من الجهاز أولًا
async function model(req){
  const c=await caches.open(C_MODEL);const hit=await c.match(req.url);if(hit)return hit;
  const r=await fetch(req);if(r.ok)c.put(req.url,r.clone());return r;
}

// ملفات المكتبة: من الإنترنت إن توفّر (لأحدث نسخة)، وإلا من الجهاز
async function site(req){
  const c=await caches.open(C_FILES);
  let u=new URL(req.url);u.hash='';
  const key=u.pathname.endsWith('/')?new URL('index.html',u).href:u.href;
  const fromCache=()=>c.match(key,{ignoreSearch:true});
  // نسأل الخادم دائمًا عن أحدث نسخة (لا نكتفي بذاكرة المتصفح المؤقتة)، فيصل كل تحديث فور نشره
  const net=fetch(req.url,{cache:'no-cache',credentials:'same-origin'}).then(r=>{if(r.ok&&req.method==='GET'){const clean=key.split('?')[0];c.put(clean,r.clone())}return r});
  const page=req.mode==='navigate'||/\.(html|js|json)$/.test(u.pathname)||u.pathname.endsWith('/');
  const timeout=new Promise(res=>setTimeout(res,page?9000:4000)); // الصفحات والبرامج: ننتظر الخادم أطول قبل اللجوء للنسخة المحفوظة
  try{const r=await Promise.race([net,timeout]);if(r)return r}catch(e){}
  const hit=await fromCache();if(hit)return hit;
  try{return await net}catch(e){}
  return new Response('<!doctype html><meta charset="utf-8"><body dir="rtl" style="font-family:sans-serif;padding:2em">هذه الصفحة لم تُحفظ بعد على الجهاز. افتحيها مرة واحدة وأنتِ متصلة بالإنترنت.</body>',{status:503,headers:{'Content-Type':'text/html; charset=utf-8'}});
}

self.addEventListener('fetch',e=>{
  const req=e.request;if(req.method!=='GET')return;
  const u=new URL(req.url);
  if(u.hostname.endsWith('everyayah.com'))return e.respondWith(audio(req));
  if(u.hostname==='fonts.googleapis.com'||u.hostname==='fonts.gstatic.com')return e.respondWith(font(req));
  if(u.hostname==='cdn.jsdelivr.net'&&u.pathname.startsWith('/npm/onnxruntime-web@'))return e.respondWith(model(req));
  if(u.origin===self.location.origin&&u.pathname.endsWith('/version.json'))return; // رقم الإصدار يُسأل عنه الخادم مباشرة
  if(u.origin===self.location.origin&&req.url.startsWith(base))return e.respondWith(site(req));
});

self.addEventListener('message',e=>{
  const d=e.data||{};
  if(d.type==='hadid-status')e.waitUntil((async()=>{
    const c=await caches.open(C_FILES);let m={};try{const r=await c.match(META);if(r)m=await r.json()}catch(x){}
    const total=Object.keys(FILES).length,done=Object.keys(FILES).filter(f=>m[f]===FILES[f]).length;
    (e.source||{postMessage(){}}).postMessage({type:done>=total?'hadid-ready':'hadid-progress',done,total});
    if(done<total)await syncFiles();
  })());
});
