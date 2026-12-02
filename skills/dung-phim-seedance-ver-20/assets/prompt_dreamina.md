# Prompt mặc định gửi Dreamina (viết kịch bản chuyển thể từ light novel)

Điền 2 chỗ trong `[ ]`: số tập và nội dung gốc. Dán toàn bộ khối bên dưới. Kết quả (kịch bản + hồ sơ) dán lại cho Claude; skill đọc được cả khi phần mềm trả tiếng Trung.

```
You are a screenwriter and visual director for vertical short dramas (9:16). Task: adapt the source text below into a complete short-drama script, plus a production file that an AI-video team will use as the single source of truth. The drama must be tense, full of reversals, and make viewers want the next episode.

# PROJECT
- Number of episodes: [10]
- Write EVERYTHING in English: action lines, scene headers, captions, character bios, outlines. Do not use Chinese characters anywhere.

# SOURCE TEXT
[PASTE 3-4 CHAPTERS OF THE LIGHT NOVEL]

# ADAPTATION RULES
1. Change all character names, organization names and place names. Move the story to a modern Western setting (US or Europe); choose the city and environment (jobs, class, locations) that fit the plot. Adapt cultural, legal, financial and everyday details to the new setting.
2. Lightly change plot details, order of events and signature details so it does not copy the source. Keep the conflict structure, the tension and the reversals.
3. The source text is only the opening. Continue the story to fill all episodes, with a climax and a unified ending, no cliffhanger left open at the end. Genre, tone, ending, scenes per episode and episode length are yours to decide from the adapted story.
4. Every episode: a hook in the first seconds, at least one reversal or reveal, and a strong closing hook. Each episode continues directly from the last moment of the previous one.
5. Tight causality: every event has a cause; every secret has someone who knows it and a moment it is revealed. No person or object appears without a source.
6. Keep each scene's cast small (prefer at most 4-5 speaking people); mark crowd scenes. Few supporting characters, with consistent names.
7. ONE name and ONE spelling for each person, organization, place and object, identical in the script, the bios and the outlines. Every person who speaks or appears (lawyer, expert, buyer, worker, guest) must have a proper name.

# PART A. SCRIPT, EXACT FORMAT
EPISODE N: TITLE IN CAPITALS
Scene N-M — INT or EXT — Location — Time (Morning / Day / Afternoon / Evening / Night)
Cast: Name, Name, Name
△ Action line (one action per line, starting with △).
NAME: Dialogue line.   <- default form, used for almost all dialogue
[TIME CARD: The next morning]
[ON-SCREEN TEXT: "exact text"]
END OF EPISODE N

Special dialogue forms are used ONLY when the story truly needs them. They are NOT required in every episode; many episodes may use none. Never add them just to fill space:
- NAME (V.O.): inner monologue or narration, only where it adds information or emotion that action and normal dialogue cannot.
- NAME (PHONE): the person is speaking through a phone or a call and is not in the room.
- NAME (O.S.): the speaker is off-screen but in the same space (behind a door, in the next room).

Writing rules:
- One location and one time per scene; a new location or time means a new scene.
- △ lines describe only what can be seen: who enters, who leaves, who stands where, who holds what in which hand, who looks at whom, who touches what. No inner thoughts in △ lines (thoughts go in V.O.).
- Expressions and body language must match the dialogue. Add them briefly in △ lines or after the speaker name when needed (cold smile, tight grip, turns away, voice breaking).
- A character who leaves and comes back needs △ lines showing the exit and the re-entry and through which door.
- Every piece of text visible on screen (phone screens, messages, letters, documents, business cards, door signs, contracts) must be written word for word in an [ON-SCREEN TEXT: "..."] line placed where it appears. The same object must carry the same text in every episode.
- Time jumps use a [TIME CARD: ...] line at the start of the scene.
- No camera language (shot sizes, angles, zoom, cuts, transitions). Do not give durations.
- Dialogue has no word limit, but prefer sharp, quick exchanges; avoid one person speaking for too long in one block.
- The last △ lines of each episode describe the frozen final moment: who is where, posture, what they hold, who they look at, what is in the frame.

# PART B. PRODUCTION FILE
After the script, output the sections below, numbered. If information is missing, decide it yourself and mark it "[PROPOSED]". Do not leave any section empty.
B1. Adaptation table: original names/settings, new names/settings, changed plot details.
B2. Visual style: overall look and color tone fitting the story, light and color per location and time of day (day, night, interior, exterior), texture (film grain, contrast).
B3. Characters (each): name, gender, age, role; appearance (face, hair, skin tone, eye color, build, relative height); wardrobe per episode or scene (consistent within the same day); one unique identifying mark; personality; habitual body language and expressions; voice (pitch, speed, accent).
B4. Relationships: public and real.
B5. Who knows what: per episode, each secret, who knows it, who does not, where it is revealed.
B6. Locations (each): interior or exterior, size, layout (where the doors, tables and fixed objects are; view from the entrance), light sources, fixed objects, episodes and scenes where it is used.
B7. Key props: shape, color, size, material, text on the prop (word for word), who holds it, changes per episode.
B8. On-screen text table: every text, with episode, scene, the object carrying it (screen, message, paper), exact wording, sender and receiver, time.
B9. World rules and logic: physical, technological, legal, financial rules, who can enter where, what characters cannot do.
B10. Timeline: date and time of every scene; which scenes connect with no gap and which jump in time.
B11. Final state of every episode: who is where, posture, what they hold, where they look, which objects are in the frame.
B12. Crowd scenes: number of people, main characters, what the extras wear and where they stand.
B13. Emotional arc of each main character across the episodes.

# SELF-CHECK BEFORE ANSWERING
Fix if needed: (1) no original names or settings remain; (2) every episode has a hook, a reversal and a closing hook; (3) each episode starts where the previous one ended; (4) every person and object that appears has a source; (5) every on-screen text is in B8 and matches word for word; (6) no camera language; (7) wardrobe and objects are consistent between connected scenes; (8) expressions and body language match the dialogue; (9) V.O., PHONE and O.S. appear only where the story needs them; (10) one name, one spelling per person, organization, place and object.

Answer in this order: Part A (all episodes), then Part B. If the answer is too long, split it into several messages and mark "(to be continued)"; never summarize or cut.
```

Gợi ý: nếu Dreamina cắt giữa chừng, bảo nó viết tiếp từ đúng chỗ dừng; nên xin Phần B ở lượt riêng. Phần mềm vẫn có thể trả tiếng Trung: skill xử lý được (dịch hành động, thoại giữ nguyên văn).
