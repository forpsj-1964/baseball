const startForm = document.querySelector("#start-form");
const openStartButton = document.querySelector("#open-start-dialog");
const startDialog = document.querySelector("#start-dialog");
const rankingDialog = document.querySelector("#ranking-dialog");
const historyDialog = document.querySelector("#history-dialog");
const submitStartButton = document.querySelector("#submit-start");
const guessForm = document.querySelector("#guess-form");
const guessButton = guessForm.querySelector("button");
const userInput = document.querySelector("#user-id");
const startMessage = document.querySelector("#start-message");
const pageMessage = document.querySelector("#page-message");
const guessInput = document.querySelector("#guess-input");
const gameArea = document.querySelector("#game-area");
const resultArea = document.querySelector("#result-area");
const message = document.querySelector("#message");
const attemptCounter = document.querySelector("#attempt-counter");
const attemptList = document.querySelector("#attempt-list");
const hitSlots = document.querySelector("#hit-slots");
const maxAttempts = Number(document.querySelector(".layout").dataset.maxAttempts);
const attemptHistory = [];

async function requestJson(path, data) {
  const options = data === undefined ? {} : {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  };
  const response = await fetch(path, options);
  const payload = await response.json();
  if (!response.ok) {
    const error = new Error(payload.error || "요청을 처리하지 못했습니다.");
    error.payload = payload;
    throw error;
  }
  return payload;
}

function showError(error, target = message) {
  target.textContent = error.message;
  target.classList.add("error");
  target.hidden = false;
}

function drawHitPanel(history) {
  hitSlots.replaceChildren();
  const slots = [...history.slice(-3)];
  while (slots.length < 3) slots.unshift(null);

  for (const guess of slots) {
    const slot = document.createElement("div");
    slot.className = guess ? "hit-guess blink" : "hit-guess empty";
    slot.textContent = guess || "---";
    hitSlots.append(slot);
  }
}

function drawAttemptBoard(history) {
  attemptList.replaceChildren();
  for (let index = 0; index < maxAttempts; index += 1) {
    const attempt = history[index];
    const row = document.createElement("li");
    row.className = attempt ? "attempt-row played" : "attempt-row";
    row.setAttribute("aria-label", attempt
      ? `${index + 1}회 ${attempt.guess} ${attempt.strikes}s ${attempt.balls}b`
      : `${index + 1}회 미사용`);

    const number = document.createElement("span");
    number.className = "attempt-number";
    number.textContent = `${index + 1}회`;

    const guess = document.createElement("span");
    guess.className = "attempt-guess";
    guess.textContent = attempt ? attempt.guess : "---";

    const score = document.createElement("span");
    score.className = "attempt-score";
    score.textContent = attempt
      ? `${attempt.strikes}s ${attempt.balls}b`
      : "-s -b";

    row.append(number, guess, score);
    attemptList.append(row);
  }
}

function renderRecords(data) {
  const rankingBody = document.querySelector("#ranking-body");
  const historyBody = document.querySelector("#history-body");
  document.querySelector("#ranking-date").textContent = `${data.ranking_date} 기준`;
  rankingBody.replaceChildren();
  historyBody.replaceChildren();
  document.querySelector("#ranking-empty").hidden = data.ranking.length > 0;
  document.querySelector("#history-empty").hidden = data.history.length > 0;

  for (const row of data.ranking) {
    const tr = document.createElement("tr");
    for (const value of [row.rank, row.user_id, row.time, row.attempts]) {
      const td = document.createElement("td");
      td.textContent = value;
      tr.append(td);
    }
    rankingBody.append(tr);
  }

  for (const row of data.history) {
    const tr = document.createElement("tr");
    for (const value of [row.user_id, row.time, row.attempts]) {
      const td = document.createElement("td");
      td.textContent = value;
      tr.append(td);
    }
    const result = document.createElement("td");
    result.textContent = row.result;
    result.className = row.result === "WIN" ? "result-win" : "result-loss";
    tr.append(result);
    historyBody.append(tr);
  }
}

async function refreshRecords() {
  renderRecords(await requestJson("/api/records"));
}

function openRecordsDialog(dialog) {
  const otherDialog = dialog === rankingDialog ? historyDialog : rankingDialog;
  if (otherDialog.open) otherDialog.close();
  if (!dialog.open) dialog.showModal();
}

async function refreshAndOpenRecords(dialog, notice) {
  notice.textContent = "";
  try {
    await refreshRecords();
  } catch (error) {
    notice.textContent = error.message;
  }
  openRecordsDialog(dialog);
}

function showActiveGame(state) {
  openStartButton.hidden = true;
  if (startDialog.open) startDialog.close();
  gameArea.hidden = false;
  resultArea.hidden = true;
  document.querySelector("#player-name").textContent = state.user_id;
  attemptCounter.textContent = `${state.attempts} / ${maxAttempts}`;
  drawHitPanel(state.hit_history);
}

async function showGameResult(result) {
  gameArea.hidden = true;
  resultArea.hidden = false;
  const title = document.querySelector("#result-title");
  title.textContent = result.won ? "정답입니다!" : "게임 종료";
  title.classList.toggle("loss", !result.won);
  const details = document.querySelector("#result-details");
  details.textContent = result.won
    ? `${result.record.time} · ${result.record.attempts}회 시도`
    : `정답은 ${result.answer} 입니다. ${result.record.time} · ${result.record.attempts}회 시도`;
  const rankingNotice = document.querySelector("#ranking-notice");
  const historyNotice = document.querySelector("#history-notice");
  rankingNotice.textContent = result.error || "";
  historyNotice.textContent = "";
  if (result.error) {
    details.textContent += ` · ${result.error}`;
  }
  try {
    await refreshRecords();
  } catch (error) {
    details.textContent += ` · 순위를 갱신하지 못했습니다: ${error.message}`;
    rankingNotice.textContent = rankingNotice.textContent
      ? `${rankingNotice.textContent} · ${error.message}`
      : error.message;
    historyNotice.textContent = error.message;
  }
  openRecordsDialog(rankingDialog);
}

document.querySelector("#open-ranking-dialog").addEventListener("click", () => {
  refreshAndOpenRecords(rankingDialog, document.querySelector("#ranking-notice"));
});

document.querySelector("#open-history-dialog").addEventListener("click", () => {
  refreshAndOpenRecords(historyDialog, document.querySelector("#history-notice"));
});

document.querySelector("#close-ranking-dialog").addEventListener("click", () => {
  rankingDialog.close();
});

document.querySelector("#close-history-dialog").addEventListener("click", () => {
  historyDialog.close();
});

openStartButton.addEventListener("click", () => {
  startMessage.textContent = "";
  startMessage.classList.remove("error");
  startDialog.showModal();
  userInput.focus();
});

document.querySelector("#cancel-start").addEventListener("click", () => {
  startDialog.close();
});

startForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  startMessage.textContent = "";
  startMessage.classList.remove("error");
  submitStartButton.disabled = true;
  try {
    const state = await requestJson("/api/start", { user_id: userInput.value });
    attemptHistory.length = 0;
    drawAttemptBoard(attemptHistory);
    showActiveGame({ ...state, attempts: 0, hit_history: [] });
    guessInput.focus();
  } catch (error) {
    showError(error, startMessage);
  } finally {
    submitStartButton.disabled = false;
  }
});

guessForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  message.textContent = "";
  message.classList.remove("error");
  guessButton.disabled = true;
  try {
    const result = await requestJson("/api/guess", { guess: guessInput.value });
    attemptCounter.textContent = `${result.attempt} / ${maxAttempts}`;
    attemptHistory[result.attempt - 1] = {
      guess: guessInput.value.toLowerCase(),
      strikes: result.strikes,
      balls: result.balls,
    };
    drawAttemptBoard(attemptHistory);
    drawHitPanel(result.hit_history);
    guessInput.value = "";

    if (result.finished) {
      await showGameResult(result);
    } else {
      message.textContent = `${result.strikes} Strike · ${result.balls} Ball`;
      guessInput.focus();
    }
  } catch (error) {
    if (error.payload && error.payload.finished) {
      await showGameResult(error.payload);
    } else {
      showError(error);
    }
  } finally {
    guessButton.disabled = false;
  }
});

document.querySelector("#restart-button").addEventListener("click", () => {
  resultArea.hidden = true;
  openStartButton.hidden = false;
  startDialog.showModal();
  userInput.focus();
});

async function initialize() {
  openStartButton.disabled = true;
  try {
    await Promise.all([
      requestJson("/api/reset", {}),
      refreshRecords(),
    ]);
    drawHitPanel([]);
    drawAttemptBoard([]);
  } catch (error) {
    showError(error, pageMessage);
  } finally {
    openStartButton.disabled = false;
  }
}

initialize();
