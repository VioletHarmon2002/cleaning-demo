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
        board.textContent = "Cleaners: " + data.cleaners.length + ", visits: " + data.visits.length;  
    }  catch(error) {
        console.log(error)
        board.textContent = "Could not load the content"
    }
}
getBoard()



