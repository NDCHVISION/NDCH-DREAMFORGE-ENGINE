# LinkedIn record (NDCH company page)

Checked on LinkedIn on 2026-11-28. The post copy for every reel is in the post kit (`npm run posts -- 026 linkedin`); this page only tracks what is live and what is left.

## Status

| Reel | State on LinkedIn | Plan |
| --- | --- | --- |
| 027 BEARING | Live, without `#NDCH` | Leave as is (live posts aren't edited) |
| 028 RUN | Live, without `#NDCH` | Leave as is |
| 026 INVENTORY | Scheduled post failed with a video error, never published | Delete the failed post, upload again for Tue Dec 1, 8:00 AM CT |
| 029 PRESENCE | Not uploaded | Tue Dec 8, 8:00 AM CT |
| 030 RECEPTION | Not uploaded | Tue Dec 15, 8:00 AM CT |
| 031 SAME IRON | Scheduled Dec 4, video title "031 \| SAME IRON" | Tue Dec 22, 8:00 AM CT |

One reel a week finishes the series. The dates are also in each reel's `schedule.linkedin`.

## Upload prompt (for Claude on the desktop, which can attach the video file)

```
On LinkedIn, use only the NDCH company page (admin view). Show me each screen before you press Schedule or Delete, and wait for my yes.

1. Create > Start a post > clock icon > View all scheduled posts. Delete the failed 026 INVENTORY post.
2. For each reel below: Start a post > Video > attach the vertical video file > set the video title > paste the post text exactly as the post kit gives it (npm run posts -- <number> linkedin) > clock icon > set the date and time > Schedule.
   - 026 | INVENTORY: Tue Dec 1, 8:00 AM CT
   - 029 | PRESENCE: Tue Dec 8, 8:00 AM CT
   - 030 | RECEPTION: Tue Dec 15, 8:00 AM CT
3. Open View all scheduled posts again and confirm all three show with no error.
Don't edit any live post. No heart emojis, and no promises about when the next post comes.
```
