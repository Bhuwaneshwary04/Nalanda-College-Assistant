/*
 * Nalanda College - EduBot
 * Student chatbot interface
 * NLP processing is handled by the Flask backend.
 */

const COLLEGE = "Nalanda College";

/* ---------- 6. PAGE (DOM) CODE ---------- */

if (typeof document !== "undefined") {

    // Conversation state
    const state = {
        sessionToken: null
    };

    const box = document.getElementById("messages");
    const form = document.getElementById("chatForm");
    const input = document.getElementById("chatInput");
    const shell = document.getElementById("chatShell");
    const nlpToggle = document.getElementById("nlpToggle");
    const newChatBtn = document.getElementById("newChatBtn");

    let activeRequest = null;
    let conversationVersion = 0;
    let isResponding = false;


    /* ---------- ADD CHAT MESSAGE ---------- */

    function addTurn(role, text, extra, autoScroll = true) {

        const turn = document.createElement("div");
        turn.className = "turn " + role;

        const bubble = document.createElement("p");
        bubble.className = "bubble";
        bubble.textContent = text;

        turn.appendChild(bubble);


        // Display NLP information

        if (extra && extra.info) {

            const info = document.createElement("pre");

            info.className = "nlp-info";
            info.textContent = extra.info;

            turn.appendChild(info);
        }


        // Display suggested questions

        if (extra && extra.next && extra.next.length) {

            const wrap = document.createElement("div");

            wrap.className = "suggest";

            extra.next.forEach(label => {

                const button = document.createElement("button");

                button.type = "button";
                button.textContent = label;

                button.addEventListener("click", () => {
                    send(label);
                });

                wrap.appendChild(button);
            });

            turn.appendChild(wrap);
        }

        box.appendChild(turn);

        box.scrollTo({
            top: autoScroll ? box.scrollHeight : 0,
            behavior: "instant"
        });

        return turn;
    }



    function createFeedback(messageId, sessionToken) {

        const panel = document.createElement("div");
        panel.className = "response-feedback";

        const label = document.createElement("span");
        label.textContent = "Was this answer helpful?";

        const stars = document.createElement("div");
        stars.className = "feedback-stars";

        const comment = document.createElement("textarea");
        comment.placeholder = "Optional feedback...";
        comment.maxLength = 1000;
        comment.rows = 2;
        comment.hidden = true;

        const submit = document.createElement("button");
        submit.type = "button";
        submit.className = "feedback-submit";
        submit.textContent = "Submit feedback";
        submit.hidden = true;

        const status = document.createElement("span");
        status.className = "feedback-status";
        status.setAttribute("role", "status");

        let rating = 0;
        const buttons = [];

        for (let i = 1; i <= 5; i++) {

            const star = document.createElement("button");

            star.type = "button";
            star.textContent = "☆";
            star.setAttribute("aria-label", i + " out of 5 stars");
            star.setAttribute("aria-pressed", "false");

            star.addEventListener("click", () => {

                rating = i;

                buttons.forEach((button, index) => {
                    button.textContent =
                        index < rating ? "★" : "☆";

                    button.setAttribute(
                        "aria-pressed",
                        String(index < rating)
                    );
                });

                comment.hidden = false;
                submit.hidden = false;
            });

            buttons.push(star);
            stars.appendChild(star);
        }

        submit.addEventListener("click", async () => {

            if (!rating || submit.disabled) return;

            submit.disabled = true;
            comment.disabled = true;
            buttons.forEach(button => button.disabled = true);
            status.textContent = "Submitting...";

            try {

                const response = await fetch("/api/feedback", {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({
                        message_id: messageId,
                        session_token: sessionToken,
                        rating: rating,
                        comment: comment.value
                    })
                });

                const data = await response.json();

                if (response.status === 409) {
                    status.textContent = "Feedback already submitted.";
                    submit.hidden = true;
                    comment.hidden = true;
                    return;
                }

                if (!response.ok || !data.success) {
                    throw new Error(
                        data.error || "Unable to submit feedback."
                    );
                }

                status.textContent = "Thank you for your feedback!";
                submit.hidden = true;
                comment.hidden = true;

            } catch (error) {

                status.textContent = error.message;
                submit.disabled = false;
                comment.disabled = false;
                buttons.forEach(button => button.disabled = false);
            }
        });

        panel.append(label, stars, comment, submit, status);

        return panel;
    }

    /* ---------- WELCOME MESSAGE ---------- */

    function showWelcome() {

        addTurn(
            "bot",

            `Hello! 👋 Welcome to ${COLLEGE}.

I'm EduBot, your personal college enquiry assistant.

How can I help you today? You can type a question or choose one of the suggestions below.`,

            {
                next: [
                    "Courses offered",
                    "Admission process",
                    "Fee structure",
                    "Hostel facilities",
                    "Placements",
                    "Exam timetable"
                ]
            },
            false
        );
    }


    /* ---------- SEND MESSAGE ---------- */

    async function send(text) {

        text = text.trim();

        if (!text || isResponding) {
            return;
        }

        isResponding = true;

        const version = conversationVersion;

        const controller = new AbortController();

        activeRequest = controller;

        // Remove previous suggestions

        box.querySelectorAll(".suggest").forEach(item => {
            item.remove();
        });

        // Display student message

        addTurn("user", text);

        // Display typing animation

        const typing = addTurn("bot typing", "");

        typing.querySelector(".bubble").innerHTML =
            "<span></span><span></span><span></span>";

        try {

            // Send question to Flask backend

            const response = await fetch("/api/chat", {

                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    message: text,
                    session_token: state.sessionToken
                }),

                signal: controller.signal

            });

            const data = await response.json();

            // Ignore responses from an older conversation

            if (version !== conversationVersion) {
                return;
            }

            if (!response.ok || !data.success) {

                throw new Error(
                    data.error || "Unable to get a response."
                );

            }

            // Preserve backend conversation session

            state.sessionToken = data.session_token;

            typing.remove();

            // Display detailed backend NLP analysis

            const nlp = data.nlp_analysis || {};

            const formatList = values => {
                if (!Array.isArray(values)) {
                    return "Not performed";
                }

                return values.length
                    ? values.join(", ")
                    : "None";
            };

            const formatScore = value => {
                return typeof value === "number"
                    ? value.toFixed(3)
                    : "N/A";
            };

            const spelling = Array.isArray(nlp.spelling_corrections)
                ? nlp.spelling_corrections.map(
                    item => item.original + " → " + item.corrected
                )
                : null;

            const synonyms = Array.isArray(nlp.synonym_replacements)
                ? nlp.synonym_replacements.map(
                    item => item.original + " → " + item.replacement
                )
                : null;

            const closestQuestion = nlp.similarity_score === 0
                ? "No relevant FAQ"
                : (nlp.closest_question || "None");

            const context = data.context_analysis || {};

            const contextInfo = [
                "CONVERSATIONAL CONTEXT",
                "------------------------------",
                "Context used: " + (context.context_used ? "Yes" : "No"),
                "Original question: " + (context.original_question ?? text),
                "Previous question: " + (context.previous_question ?? "None"),
                "Previous course: " + (context.previous_course ?? "None"),
                "Previous category: " + (context.previous_category ?? "None"),
                "Current course: " + (context.current_course ?? "None"),
                "Resolved question: " + (context.resolved_question ?? text),
                "Context blocked: " + (context.blocked ? "Yes" : "No"),
                "Reason: " + (context.reason ?? "N/A"),
                ""
            ];

            const info = [
                ...contextInfo,
                "NLP PROCESSING DETAILS",
                "------------------------------",
                "Source: Flask backend",
                "",
                "1. Original text: " + (nlp.original_text ?? text),
                "2. Normalized text: " + (nlp.normalized_text ?? "N/A"),
                "3. Tokens: " + formatList(nlp.tokens),
                "4. Removed stop words: " + formatList(nlp.removed_stop_words),
                "5. Filtered tokens: " + formatList(nlp.filtered_tokens),
                "6. Spelling corrections: " + formatList(spelling),
                "7. Corrected tokens: " + formatList(nlp.corrected_tokens),
                "8. Synonym replacements: " + formatList(synonyms),
                "9. Synonym tokens: " + formatList(nlp.synonym_tokens),
                "10. Stemmed tokens: " + formatList(nlp.stemmed_tokens),
                "11. Processed text: " + (nlp.processed_text ?? "Not performed"),
                "",
                "FAQ MATCHING ANALYSIS",
                "------------------------------",
                "Matching method: " + (nlp.matching_method ?? "N/A"),
                "Closest FAQ: " + closestQuestion,
                "Cosine similarity: " + formatScore(nlp.similarity_score),
                "Similarity threshold: " + formatScore(nlp.similarity_threshold),
                "Second-best score: " + formatScore(nlp.second_best_score),
                "Score difference: " + formatScore(nlp.score_difference),
                "Ambiguity margin: " + formatScore(nlp.ambiguity_margin),
                "",
                "FINAL DECISION",
                "------------------------------",
                "FAQ matched: " + (data.matched ? "Yes" : "No"),
                "FAQ ID: " + (data.faq_id ?? "None"),
                "Reason: " + (nlp.reason ?? "Analysis unavailable")
            ].join("\n");

            // Display database-driven answer

            const botTurn = addTurn("bot", data.reply, {
                info: info,
                next: Array.isArray(data.suggestions)
                    ? data.suggestions
                    : []
            });

            if (data.bot_message_id) {
                botTurn.querySelector(".bubble").after(
                    createFeedback(
                        data.bot_message_id,
                        data.session_token
                    )
                );
                box.scrollTop = box.scrollHeight;
            }


        } catch (error) {

            if (
                error.name === "AbortError" ||
                version !== conversationVersion
            ) {
                return;
            }

            typing.remove();

            console.error("Chatbot API error:", error);

            addTurn(
                "bot",
                "Sorry, I could not connect to the chatbot service. Please try again."
            );

        } finally {

            if (version === conversationVersion) {

                typing.remove();

                isResponding = false;

                activeRequest = null;

            }

        }

    }


    /* ---------- NEW CHAT ---------- */

    function startNewChat() {

        // Invalidate the previous conversation

        conversationVersion += 1;

        // Cancel any pending frontend request

        if (activeRequest !== null) {

            activeRequest.abort();

            activeRequest = null;

        }

        isResponding = false;

        // Reset backend session token

        state.sessionToken = null;

        // Clear displayed conversation

        box.innerHTML = "";

        input.value = "";

        // Display fresh welcome message

        showWelcome();

        input.focus();

    }


    /* ---------- FORM SUBMISSION ---------- */

    form.addEventListener("submit", event => {

        event.preventDefault();

        if (isResponding) {
            return;
        }

        send(input.value);

        input.value = "";

        input.focus();
    });


    /* ---------- NLP DETAILS TOGGLE ---------- */

    nlpToggle.addEventListener("change", () => {

        shell.classList.toggle(
            "show-nlp",
            nlpToggle.checked
        );

    });


    /* ---------- NEW CHAT BUTTON ---------- */

    if (newChatBtn) {

        newChatBtn.addEventListener("click", startNewChat);

    }


    /* ---------- MOBILE NAVIGATION ---------- */

    const menuBtn = document.querySelector(".menu-btn");
    const nav = document.getElementById("nav");

    if (menuBtn && nav) {

        menuBtn.addEventListener("click", () => {

            menuBtn.setAttribute(
                "aria-expanded",
                nav.classList.toggle("open")
            );

        });

    }



    /* ---------- EXPAND AND MINIMIZE CHAT ---------- */

    const expandChatBtn =
        document.getElementById("expandChatBtn");

    // Keep the original position of the chatbot
    const chatPlaceholder = document.createComment(
        "Original chatbot position"
    );

    shell.before(chatPlaceholder);

    // Background overlay
    const overlay = document.createElement("div");

    overlay.style.cssText =
        "position:fixed; inset:0; z-index:9998;";

    function setChatExpanded(expanded) {

        if (expanded) {

            document.body.appendChild(overlay);
            document.body.appendChild(shell);

        } else {

            chatPlaceholder.after(shell);
            overlay.remove();

        }

        shell.classList.toggle("expanded", expanded);

        document.body.classList.toggle(
            "chat-expanded",
            expanded
        );

        expandChatBtn.innerHTML = expanded
            ? '<i class="fa-solid fa-compress"></i>'
            : '<i class="fa-solid fa-expand"></i>';

        const label = expanded
            ? "Minimize chatbot"
            : "Expand chatbot";

        expandChatBtn.title = label;

        expandChatBtn.setAttribute(
            "aria-label",
            label
        );

        expandChatBtn.setAttribute(
            "aria-pressed",
            String(expanded)
        );

        expandChatBtn.focus({ preventScroll: true });

    }

    if (expandChatBtn) {

        expandChatBtn.addEventListener("click", () => {

            setChatExpanded(
                !shell.classList.contains("expanded")
            );

        });

        overlay.addEventListener("click", () => {

            setChatExpanded(false);

        });

        document.addEventListener("keydown", event => {

            if (
                event.key === "Escape" &&
                shell.classList.contains("expanded")
            ) {

                setChatExpanded(false);

            }

        });

    }


    /* ---------- INITIAL WELCOME ---------- */

    showWelcome();

}
