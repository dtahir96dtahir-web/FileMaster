let selectedTool = "";

const fileInput = document.getElementById("fileInput");
const fileName = document.getElementById("fileName");
const dropArea = document.getElementById("dropArea");

function selectTool(tool) {

    selectedTool = tool;

    fileName.innerText = "Selected tool: " + tool;

    fileInput.value = "";
    fileInput.click();
}


fileInput.addEventListener("change", function () {

    if (fileInput.files.length > 0) {

        fileName.innerText =
            "Selected file: " + fileInput.files[0].name;

        showConvertButton();
    }
});


function showConvertButton() {

    let oldButton = document.getElementById("convertButton");

    if (oldButton) {
        oldButton.remove();
    }

    const button = document.createElement("button");

    button.id = "convertButton";
    button.innerText = "Start Conversion";

    button.style.padding = "12px 25px";
    button.style.marginTop = "15px";
    button.style.cursor = "pointer";

    button.onclick = convertFile;

    dropArea.appendChild(button);
}


async function convertFile() {

    if (!selectedTool) {
        alert("Please select a conversion tool.");
        return;
    }

    if (!fileInput.files.length) {
        alert("Please select a file.");
        return;
    }

    const formData = new FormData();

    formData.append("file", fileInput.files[0]);
    formData.append("tool", selectedTool);

    const button = document.getElementById("convertButton");

    button.disabled = true;
    button.innerText = "Converting... Please wait";

    try {

        const response = await fetch("/convert", {
            method: "POST",
            body: formData
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "Conversion failed.");
        }

        alert(result.message);

        const link = document.createElement("a");

        link.href = result.download_url;
        link.innerText = "Download Converted File";

        link.style.display = "block";
        link.style.marginTop = "15px";

        dropArea.appendChild(link);

    } catch (error) {

        alert(error.message);

    } finally {

        button.disabled = false;
        button.innerText = "Start Conversion";
    }
}


// Drag and drop support

dropArea.addEventListener("dragover", function (event) {
    event.preventDefault();
});

dropArea.addEventListener("drop", function (event) {

    event.preventDefault();

    if (event.dataTransfer.files.length > 0) {

        fileInput.files = event.dataTransfer.files;

        fileName.innerText =
            "Selected file: " + fileInput.files[0].name;

        showConvertButton();
    }
});