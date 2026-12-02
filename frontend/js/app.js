const board = document.getElementById("board");
const candidatesPanel = document.getElementById("candidates");
const outbox = document.getElementById("outbox");

//loading the board 

async function getBoard() {
    try {
        const response = await fetch("/api/board");

        if (!response.ok) {
            throw new Error("Error")
        }
        const data = await response.json()
        console.log(data)
        drawBoard(data);   // draw cleaners on the page
    }  catch(error) {
        console.log(error)
        board.textContent = "Could not load the content"
    }
}
getBoard()
getOutbox()   // load messages when the page opens

function drawBoard(boardData) {
    board.innerHTML = "";                              // clear Loading
    
  
    for (const cleaner of boardData.cleaners) {        // for each cleaner
       let sickLabel = "";
       if (cleaner.is_sick) {
        sickLabel = " SICK"
       }
      // show the button only for cleaners who are not sick yet
      let sickButton = "";
      if (!cleaner.is_sick) {
        sickButton = `<button class="btn" onclick="markSick(${cleaner.id})">Mark sick</button>`
      }
      board.innerHTML += `<div class="cleaner ${cleaner.is_sick ? "is-sick" : ""}">
          <span class="cleaner-name">${cleaner.name}<span class="sick-label">${sickLabel}</span></span>
          <span class="cleaner-area">${cleaner.area}</span>
          ${sickButton}
        </div>` // add a line to the page

      const myVisit = boardData.visits.filter(visit=> visit.cleaner_id === cleaner.id)
      for (const visit of myVisit) {
        board.innerHTML += `<div class="visit">
            <strong>${visit.customer_name} · ${visit.area}</strong>
            <span class="time">${formatTime(visit.start)}–${formatTime(visit.end)}</span>
          </div>`;
      }
    }
    const noCleanerVisit = boardData.visits.filter(visit=> visit.cleaner_id === null)
    if (noCleanerVisit.length > 0) {
        board.innerHTML += `<h2 class="uncovered-title">⚠ No cleaner</h2>`;
    }
    for (const visit of noCleanerVisit) {
        board.innerHTML += `<div class="visit uncovered">
            <strong>${visit.customer_name} · ${visit.area}</strong>
            <span class="time">${formatTime(visit.start)}–${formatTime(visit.end)}</span>
            <button class="btn btn-primary" onclick="findCandidates(${visit.id})">Find replacement</button>
          </div>`;
    }
  }
async function markSick(cleanerId) {
    try {
        const response = await fetch(`/api/cleaners/${cleanerId}/sick`, { method: "POST" }); // POST = action "mark sick"
        if (!response.ok) {
            throw new Error("Error")
        }
        const data = await response.json()
        getBoard()
    } catch (e) {
        console.log(e)
        board.textContent = "Could not load data"
    }

}

async function resetDemo() {
    try {
        const response = await fetch(`/api/demo/reset`, { method: "POST" }); // POST = action reset
        if (!response.ok) {
            throw new Error("Error")
        }
        getBoard()
        getOutbox()
        candidatesPanel.innerHTML = ""

    } catch (e) {
        console.log(e)
        board.textContent = "Could not load data"
    }
}

async function findCandidates(visitId) {
    candidatesPanel.innerHTML = "";
    try {
        const response = await fetch (`/api/visits/${visitId}/candidates`, {method: "GET"});
        if (!response.ok) {
            throw new Error("Error")
       }
       const data = await response.json()

       // nobody can take this visit
       if (data.length === 0) {
           candidatesPanel.innerHTML = `<h2>Replacements</h2><p class="hint">No available cleaners</p>`;
           return;   // stop here
       }

       candidatesPanel.innerHTML = `<h2>Replacements</h2><p class="hint">Best first: knows customer → same area → fewest visits</p>`;
       for (const candidate of data) {
        // each reason becomes a small "tag"
        let tags = "";
        for (const reason of candidate.reasons) {
            tags += `<span class="tag">${reason}</span>`;
        }
        candidatesPanel.innerHTML += `<div class="candidate">
            <div class="candidate-top">
              <strong>${candidate.name}</strong>
              <button class="btn btn-primary" onclick="assignCleaner(${visitId}, ${candidate.id})">Assign</button>
            </div>
            <div>${tags}</div>
          </div>`;
       }
       console.log(data)  
    } catch (e) {
        console.log(e)
    }
}
async function assignCleaner(visit_id, cleaner_id) {
    try {
        const response = await fetch(`/api/visits/${visit_id}/assign/${cleaner_id}`, { method: "POST" }); // POST = action "choose candidate"
        if (!response.ok) {
            throw new Error("Error")
        }
        const data = await response.json()
        getBoard()
        getOutbox()   // new messages were created
        candidatesPanel.innerHTML = ""
    } catch (e) {
        console.log(e)
        board.textContent = "Could not load data"
    }

}
function formatTime(isoText) {
    return new Date(isoText).toLocaleTimeString("fi-FI", { hour: "2-digit", minute: "2-digit" });
  }

// load messages from the server
async function getOutbox() {
    try {
        const response = await fetch("/api/outbox");
        if (!response.ok) {
            throw new Error("Error")
        }
        const data = await response.json()
        drawOutbox(data)   // draw messages on the page
    } catch (e) {
        console.log(e)
        outbox.textContent = "Could not load messages"
    }
}
function drawOutbox(messages) {
    outbox.innerHTML = `<h2>Automatic messages</h2><p class="hint">Created after assigning · not really sent</p>`;
    if (messages.length === 0) {
        outbox.innerHTML += `<p class="hint">No messages yet</p>`;
    }
    for (const message of messages) {
        outbox.innerHTML += `<div class="message">
            <div class="message-meta">${formatTime(message.created_at)} · ${message.channel.toUpperCase()} → ${message.recipient}</div>
            <div>${message.text}</div>
          </div>`;
    }

} 