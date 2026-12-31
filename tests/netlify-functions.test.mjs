import test from 'node:test';
import assert from 'node:assert/strict';
import crypto from 'node:crypto';
import cryptoHandler from '../netlify/functions/crypto.mjs';

process.env.APP_PASSWORD='test-only-password';
const token=()=>{const raw=crypto.randomBytes(32).toString('hex');const sig=crypto.createHmac('sha256',process.env.SESSION_SECRET||process.env.APP_PASSWORD).update(raw).digest('hex');return raw+'.'+sig};
const request=(path,auth=true)=>new Request('https://example.test/.netlify/functions/'+path,{headers:auth?{authorization:'Bearer '+token()}: {}});

test('crypto endpoint is publicly readable for temporary trial and validates parameters',async()=>{const r=await cryptoHandler(request('crypto?symbol=BAD&timeframe=1h&limit=300',false));assert.equal(r.status,400)});
test('crypto endpoint validates parameters before provider call',async()=>{const r=await cryptoHandler(request('crypto?symbol=BAD&timeframe=1h&limit=300'));assert.equal(r.status,400)});
