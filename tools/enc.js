const fs=require('fs'),c=require('crypto');
const pw=fs.readFileSync(process.env.PWFILE,'utf8').trim();
const data=JSON.stringify({wb:JSON.parse(fs.readFileSync(process.env.W+'/wb.json')),budget:JSON.parse(fs.readFileSync(process.env.W+'/budget.json'))});
const salt=c.randomBytes(16),iv=c.randomBytes(12),it=300000;
const key=c.pbkdf2Sync(pw,salt,it,32,'sha256');
const ci=c.createCipheriv('aes-256-gcm',key,iv);const ct=Buffer.concat([ci.update(data,'utf8'),ci.final(),ci.getAuthTag()]);
console.log(JSON.stringify({salt:salt.toString('base64'),iv:iv.toString('base64'),it,ct:ct.toString('base64')}));
