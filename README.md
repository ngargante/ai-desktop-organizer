# AI Desktop Organizer

This project organizes files on your computer using Ollama AI for smart classification.

## How it works

The script:

1. Scans your download folder (or any folder you choose).  
2. Uses AI to classify files into categories.  
3. Moves files into a master folder (`Organized` by default).

## How to run

1. Install [Ollama](https://ollama.com/download) on your system.    

2. Install the required Python packages. From your project folder, run:

> pip install pypdf ollama

3. Run the script:

> python organize.py

The script will classify and move files into the master folder.

## Configuring paths

By default:

- Downloads folder: your system's default downloads folder  
- Master folder: `Documents/Organized` (on Mac/Linux: `~/Documents/Organized`; on Windows: `%USERPROFILE%\Documents\Organized`)

You can change the master folder location by editing `config.py`. 

## Notes

- The script requires Ollama to classify files. It won’t work without Ollama running locally.  
- Make sure all dependencies (`pypdf` and `ollama`) are installed via pip.  


