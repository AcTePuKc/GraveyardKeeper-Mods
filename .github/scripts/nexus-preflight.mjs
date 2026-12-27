// Read-only checks before an explicitly enabled release can upload to Nexus.
const env = process.env;
const { NEXUS_API_KEY, NEXUS_GAME_DOMAIN, NEXUS_MOD_ID, NEXUS_FILE_ID, EXPECTED_PAGE_NAME, EXPECTED_FILE_NAME, UPLOAD_MODE, ORIGINAL_IDS } = env;
function check(value, message) { if (!value) throw new Error(message); }
check(NEXUS_API_KEY && NEXUS_GAME_DOMAIN === 'graveyardkeeper', 'Missing API key or wrong game');
check(/^[1-9][0-9]*$/.test(NEXUS_MOD_ID || ''), 'Missing or invalid translation page ID');
check(!ORIGINAL_IDS.split(',').includes(NEXUS_MOD_ID), 'Refusing to upload to an original mod page');
check(['first', 'update'].includes(UPLOAD_MODE), 'Publication disabled');
check(UPLOAD_MODE === 'first' ? !NEXUS_FILE_ID : Boolean(NEXUS_FILE_ID), 'First/update mode does not match file ID configuration');
async function get(route) {
  const r = await fetch('https://api.nexusmods.com/v3' + route, {
    headers: { apikey: NEXUS_API_KEY, 'User-Agent': 'AcTePuKc/GraveyardKeeper-Bulgarian' },
    redirect: 'error'
  });
  check(r.ok, 'Nexus preflight returned HTTP ' + r.status);
  return (await r.json()).data;
}
const page = await get('/games/graveyardkeeper/mods/' + encodeURIComponent(NEXUS_MOD_ID));
check(page?.id && String(page.game_scoped_id) === NEXUS_MOD_ID, 'Nexus page ID mismatch');
check(page.name === EXPECTED_PAGE_NAME, 'Nexus page title mismatch; check the manifest and secret');
const data = await get('/mods/' + encodeURIComponent(page.id) + '/files');
check(Array.isArray(data?.mod_files), 'Nexus file list format unexpected');
if (env.OPTIONAL_PREVIEW === 'true') {
  check(NEXUS_MOD_ID === '237' && EXPECTED_FILE_NAME === 'Graveyard Keeper - Optional Mods Bulgarian Preview', 'Wrong optional preview destination');
  const main = data.mod_files.find(f => String(f.id) === env.NEXUS_BASE_FILE_ID);
  check(main && main.name === 'Graveyard Keeper - Bulgarian Localization', 'Base file group not verified');
  check(!NEXUS_FILE_ID || NEXUS_FILE_ID !== env.NEXUS_BASE_FILE_ID, 'Refusing to update base group');
  if (UPLOAD_MODE === 'first') {
    check(!data.mod_files.some(f => f.name === EXPECTED_FILE_NAME), 'Optional group already exists; use verified update ID');
  } else {
    const file = data.mod_files.find(f => String(f.id) === NEXUS_FILE_ID);
    check(file && file.name === EXPECTED_FILE_NAME, 'Optional group ID/name mismatch');
  }
} else if (UPLOAD_MODE === 'first') {
  check(data.mod_files.length === 0, 'File already exists; inspect Files and configure update mode');
} else {
  const file = data.mod_files.find(f => String(f.id) === NEXUS_FILE_ID);
  check(file && file.name === EXPECTED_FILE_NAME, 'File-group ID/name does not belong to the selected translation page');
}
console.log('Nexus destination verified: ' + EXPECTED_PAGE_NAME);
