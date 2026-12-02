const board = document.getElementById("board");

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
        board.innerHTML += `<div>No cleaner: ${visit.customer_name}· ${visit.area} ${formatTime(visit.start)} ${formatTime(visit.end)}</div>`;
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

function formatTime(isoText) {
    return new Date(isoText).toLocaleTimeString("fi-FI", { hour: "2-digit", minute: "2-digit" });
  }