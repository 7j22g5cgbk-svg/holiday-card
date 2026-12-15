// All card wording in one place. Sign-off name: change FROM only.
// DE uses Swiss spelling (ss, no eszett). Tone keys: friend, client, both (default).
var FROM="Nicole";
var TEXTS={
  en:{
    friend:{h:"Happy Holidays",m:"May the days ahead be calm, bright and full of good people.",s:["Warm wishes,",FROM],hi:function(n){return n?"Dear "+n+",":"Hello,"},title:"Happy Holidays"},
    client:{h:"Season’s Greetings",m:"Thank you for your trust and our work together this year.",s:["Warm regards,",FROM],hi:function(n){return n?"Dear "+n+",":"Hello,"},title:"Season’s Greetings"},
    both:{h:"Happy Holidays",m:"And a Happy New Year.",s:[FROM],hi:function(n){return n?"Dear "+n+",":"Hello,"},title:"Happy Holidays"}
  },
  de:{
    friend:{h:"Schöne Feiertage",m:"Mögen die kommenden Tage ruhig, hell und voller guter Menschen sein.",s:["Herzlich,",FROM],hi:function(n){return n?"Hallo "+n+",":"Hallo,"},title:"Schöne Feiertage"},
    client:{h:"Frohe Festtage",m:"Herzlichen Dank für Ihr Vertrauen und die gute Zusammenarbeit in diesem Jahr.",s:["Mit besten Grüssen,",FROM],hi:function(n){return n?"Guten Tag "+n+",":"Guten Tag,"},title:"Frohe Festtage"},
    both:{h:"Schöne Feiertage",m:"Und ein gutes neues Jahr.",s:[FROM],hi:function(n){return n?"Hallo "+n+",":"Hallo,"},title:"Schöne Feiertage"}
  }
};
// Default text (no ?t=) is the friend text (option 2).
TEXTS.en.both=TEXTS.en.friend;TEXTS.de.both=TEXTS.de.friend;
// Reads ?l= ?t= ?n= ; unknown values fall back to en / both / no name.
function readParams(q){
  var p=new URLSearchParams(q),l=(p.get("l")||"").toLowerCase(),t=(p.get("t")||"").toLowerCase();
  return {l:TEXTS[l]?l:"en",t:(t==="friend"||t==="client")?t:"both",n:(p.get("n")||"").trim().slice(0,40)};
}
