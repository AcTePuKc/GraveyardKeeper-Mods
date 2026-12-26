import { test } from 'node:test';
import assert from 'node:assert/strict';

const defaults = {
  NEXUS_API_KEY:'test-only', NEXUS_GAME_DOMAIN:'graveyardkeeper',
  NEXUS_MOD_ID:'1234', NEXUS_FILE_ID:'5678',
  EXPECTED_PAGE_NAME:'Save Now - Bulgarian Translation',
  EXPECTED_FILE_NAME:'Save Now - BG', UPLOAD_MODE:'update',
  ORIGINAL_IDS:'41,62,51'
};
const page = { id:'999999',game_scoped_id:'1234',name: defaults.EXPECTED_PAGE_NAME };
const files = {mod_files:[{id:'5678',name:defaults.EXPECTED_FILE_NAME}]};
let i=0;
async function trial(overrides={}, pageData=page, filesData=files){
  Object.assign(process.env, defaults, overrides);
  const calls=[];
  globalThis.fetch = async (url, opts) => {
    calls.push(url);
    assert.equal(opts.headers.apikey,'test-only');
    assert.equal(opts.method,undefined);
    return {ok:true, json:async()=>({data:url.includes('/files')?filesData:pageData})};
  };
  await import('../.github/scripts/nexus-preflight.mjs?trial='+ (++i));
  return calls;
}
test('update matches the exact page and file',async()=>{assert.equal((await trial()).length,2)});
test('first upload requires an empty page',async()=>{assert.equal((await trial({UPLOAD_MODE:'first',NEXUS_FILE_ID:''},page,{mod_files:[]})).length,2)});
test('refuse original page',async()=>{await assert.rejects(trial({NEXUS_MOD_ID:'41'}),/original mod page/)});
test('refuse unexpected title',async()=>{await assert.rejects(trial({}, {...page,name:'Wrong page'}),/title mismatch/)});
test('refuse wrong file group',async()=>{await assert.rejects(trial({NEXUS_FILE_ID:'8888'}),/does not belong/)});
test('refuse first upload to populated page',async()=>{await assert.rejects(trial({UPLOAD_MODE:'first',NEXUS_FILE_ID:''}),/already exists/)});
test('refuse update without group',async()=>{await assert.rejects(trial({NEXUS_FILE_ID:''}),/does not match/)});
test('refuse disabled upload',async()=>{await assert.rejects(trial({UPLOAD_MODE:'disabled'}),/disabled/)});
