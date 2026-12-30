import test from 'node:test';
import assert from 'node:assert/strict';
import crypto from 'node:crypto';
import cryptoHandler from '../netlify/functions/crypto.mjs';
import indiaHandler from '../netlify/functions/india.mjs';

process.env.APP_PASSWORD='test-only-password';
const token=()=>{const raw=crypto.randomBytes(32).toString('hex');const sig=crypto.createHmac('sha256',process.env.SESSION_SECRET||process.env.APP_PASSWORD).update(raw).digest('hex');return raw+'.'+sig};
const request=(path,auth=true)=>new Request('https://example.test/.netlify/functions/'+path,{headers:auth?{authorization:'Bearer '+token()}: {}});

test('crypto endpoint rejects requests without session',async()=>{const r=await cryptoHandler(request('crypto',false));assert.equal(r.status,401)});
test('crypto endpoint validates parameters before provider call',async()=>{const r=await cryptoHandler(request('crypto?symbol=BAD&timeframe=1h&limit=300'));assert.equal(r.status,400)});
test('India endpoint rejects requests without session',async()=>{const r=await indiaHandler(request('india',false));assert.equal(r.status,401)});
test('India endpoint validates instrument and timeframe',async()=>{const r=await indiaHandler(request('india?symbol=INVALID&timeframe=1h&limit=300'));assert.equal(r.status,400)});
