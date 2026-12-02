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
      board.innerHTML += `<div>${cleaner.name}${sickLabel} <button onclick="markSick(${cleaner.id})">Mark Sick </button></div>` // add a line to the page

      const myVisit = boardData.visits.filter(visit=> visit.cleaner_id === cleaner.id)
      for (const visit of myVisit) {
        board.innerHTML += `<div>${visit.customer_name} · ${visit.area} ${formatTime(visit.start)} ${formatTime(visit.end)}</div>`;
      }
    }
    const noCleanerVisit = boardData.visits.filter(visit=> visit.cleaner_id === null)
    for (const visit of noCleanerVisit) {
        board.innerHTML += `<div>No cleaner: ${visit.customer_name}· ${visit.area} ${formatTime(visit.start)} ${formatTime(visit.end)}<button onclick="findCandidates(${visit.id})">Find replacement</button></div>`;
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
       for (const candidate of data) {
        candidatesPanel.innerHTML += `<div>${candidate.name}: ${candidate.reasons.join(", ")} <button onclick="assignCleaner(${visitId}, ${candidate.id})">Assign</button></div>`;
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
    outbox.innerHTML = ""
    for (const message of messages) {
        outbox.innerHTML += `<div>${formatTime(message.created_at)} · ${message.channel} → ${message.recipient}: ${message.text}</div>`;
    }

} 