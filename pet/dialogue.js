export function siteAge(now=new Date()) {
 const parts=new Intl.DateTimeFormat('en-US',{timeZone:'Asia/Shanghai',year:'numeric',month:'numeric',day:'numeric'}).formatToParts(now);
 const get=type=>Number(parts.find(p=>p.type===type).value);
 const elapsed=Math.max(0,Math.floor((Date.UTC(get('year'),get('month')-1,get('day'))-Date.UTC(2026,2,18))/86400000));
 return {elapsed,day:elapsed+1};
}
export function greetingLines(now=new Date()) {
 const age=siteAge(now);
 return [
  '欢迎来到纸船的小站！',
  '你好呀，我叫 Pinky，是纸船小站的小伙伴，很高兴认识你！',
  `小站建于2026年3月18日，今天是建站第${age.day}天啦！`,
  `纸船的小站已经陪伴大家${age.elapsed}天啦，谢谢你来看我～`,
  'Pinky 会在这里陪着你，慢慢逛，不着急～',
  '要不要去看看纸船最近写的博客？',
  '笔记里藏着好多小发现，一起去逛逛吧！',
  '今天也要加油哦，累了记得休息一下～',
  '无论晴天还是雨天，这里都欢迎你！',
  '谢谢你来做客，愿你今天有个好心情～'
 ];
}
