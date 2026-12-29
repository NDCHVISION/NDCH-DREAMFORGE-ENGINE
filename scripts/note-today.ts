/** npm run note [-- YYYY-MM-DD]: the Instagram profile note for that day. */
import { centralDate, loadNotes, noteFor } from '../lib/profile-notes.js';

const date = process.argv[2] ?? centralDate();
const hit = noteFor(loadNotes(), date);
if (!hit) {
  console.error(`No note line for ${date}. Add lines to posts/instagram/notes.json (Astra first).`);
  process.exit(1);
}
console.log(hit.line);
console.error(`${date}: line ${hit.index + 1}, ${hit.left} left`);
