import fs from "node:fs";
import assert from "node:assert/strict";
import { translations } from "./locales.mjs";

const origin = "https://tesfac.vercel.app/";
const pages = {
  home: {ko:"index.html",en:"en.html",pl:"pl.html",ja:"ja.html"},
  guide: {ko:"guide.html",en:"guide-en.html",pl:"guide-pl.html",ja:"guide-ja.html"},
  inquiry: {ko:"inquiry.html",en:"inquiry-en.html",pl:"inquiry-pl.html",ja:"inquiry-ja.html"}
};
const languages = {ko:"한글",en:"EN",pl:"PL",ja:"日本語"};
const labels = {ko:"언어 선택",en:"Language selection",pl:"Wybór języka",ja:"言語選択"};
const attributes = {
  "TESFAC home": ["Strona główna TESFAC","TESFACホーム"],
  "Main navigation": ["Menu główne","メインメニュー"],
  "Equipment index": ["Spis urządzeń","設備目次"]
};
const originals = Object.fromEntries(Object.entries(pages).map(([type,files])=>[type,fs.readFileSync("dist/"+files.en,"utf8")]));
for(const [type,files] of Object.entries(pages)){
  for(const [locale,column] of [["pl",1],["ja",2]]){
    const dictionary = new Map(translations.map(row=>[row[0],row[column]]));
    let html=originals[type].replace('<html lang="en">','<html lang="'+locale+'">');
    html=html.replace(/>([^<>]+)</g,(match,value)=>{
      const text=value.trim();
      if(!text || !/[A-Za-z]/.test(text))return match;
      if(["TESFAC","EN","PL","KS B 6210:2014","KS B ISO 9809-1:2019","ISO 9809-4:2026","ASME BPVC VIII-3:2025"].includes(text))return match;
      assert(dictionary.has(text),"Missing translation: "+text);
      return ">"+value.replace(text,dictionary.get(text))+"<";
    });
    for(const [source,targets] of Object.entries(attributes)){
      html=html.replaceAll('aria-label="'+source+'"','aria-label="'+targets[column-1]+'"');
    }
    html=html.replace(/alt="([^"]+)"/g,(_,alt)=>'alt="'+(dictionary.get(alt)|| (locale==="pl"?"Urządzenie TESFAC":"TESFAC設備"))+'"');
    html=html.replace(/(<meta name="description" content=")[^"]+"/,'$1'+(locale==="pl"?"Urządzenia wysokociśnieniowe i badania ciśnieniowe TESFAC":"TESFACの高圧設備と圧力試験サービス")+'"');
    for(const entries of Object.values(pages)) {
      html=html.replaceAll('href="'+entries.en, 'href="'+entries[locale]);
    }
    for(const section of ['composite','composite-liner','composite-winding','composite-testing','composite-analysis','composite-certification']) html=html.replaceAll('href="'+section+'-en.html"','href="'+section+'-'+locale+'.html"');
    html=html.replace(/(<link rel="canonical" href=")[^"]+"/,'$1'+origin+files[locale]+'"');
    fs.writeFileSync("dist/"+files[locale],html);
  }
}
for(const [type,files] of Object.entries(pages)){
  for(const [locale,file] of Object.entries(files)){
    let html=fs.readFileSync("dist/"+file,"utf8");
    const switcher='<nav class="language-switch" aria-label="'+labels[locale]+'">\n'+Object.entries(files).map(([language,path])=>
      '      <a href="'+path+'" lang="'+language+'" hreflang="'+language+'" aria-label="'+({ko:"한국어",en:"English",pl:"Polski",ja:"日本語"}[language])+'"'+(language===locale?' aria-current="page"':'')+'>'+languages[language]+'</a>').join("\n")+'\n    </nav>';
    html=html.replace(/<nav class="language-switch"[^>]*>[\s\S]*?<\/nav>/,switcher);
    html=html.replace(/<link rel="alternate"[^>]+>\r?\n/g,"");
    html=html.replace('<meta name="theme-color"',Object.entries(files).map(([language,path])=>'<link rel="alternate" hreflang="'+language+'" href="'+origin+path+'">').join("\n")+'\n<meta name="theme-color"');
    fs.writeFileSync("dist/"+file,html);
  }
}
const docs = new Map(Object.values(pages).flatMap(files=>Object.values(files)).map(file=>[file,fs.readFileSync("dist/"+file,"utf8")]));
for(const [file,html] of docs){
  const switcher=html.match(/<nav class="language-switch"[\s\S]*?<\/nav>/)[0];
  assert.equal([...switcher.matchAll(/<a /g)].length,4);
  assert.equal([...switcher.matchAll(/aria-current="page"/g)].length,1);
  for(const [,url] of html.matchAll(/(?:href|src)="([^"]+)"/g)){
    if(/^[a-z]+:/i.test(url))continue;
    const [path,hash]=url.split("#");
    const dest=path==="./"?"index.html":path.replace(/^\.\//,"")||file;
    assert(fs.existsSync("dist/"+dest),file+" → "+url);
    if(hash)assert(docs.get(dest)?.includes('id="'+hash+'"'),file+" → "+url);
  }
}
console.log("Verified 12 localized pages and all language links, assets and anchors.");
