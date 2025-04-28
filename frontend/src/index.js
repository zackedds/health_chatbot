// import React from 'react';
// import ReactDOM from 'react-dom/client';
// import './index.css';
// import App from './App';
// import reportWebVitals from './reportWebVitals';

// const root = ReactDOM.createRoot(document.getElementById('root'));
// root.render(
//   <React.StrictMode>
//     <App />
//   </React.StrictMode>
// );

// // If you want to start measuring performance in your app, pass a function
// // to log results (for example: reportWebVitals(console.log))
// // or send to an analytics endpoint. Learn more: https://bit.ly/CRA-vitals
// reportWebVitals();

import React from "react";
import ReactDOM from "react-dom/client";
import { useState } from 'react'

import Box from '@mui/material/Box'
import Button from '@mui/material/Button'
import OutlinedInput from '@mui/material/OutlinedInput'
import InputAdornment from '@mui/material/InputAdornment'
import FormControl from "@mui/material/FormControl"
import InputLabel from "@mui/material/InputLabel"
import { useEffect, useRef } from "react";
import Dialog from '@mui/material/Dialog';
import DialogTitle from '@mui/material/DialogTitle';
import DialogContent from '@mui/material/DialogContent';
import DialogActions from '@mui/material/DialogActions';
import OriginalWebsite from "./original";

import "../src/styles.css"

function ChatBot() {
  const elementRef = useRef(null);
  const debounceTimeoutRef = useRef(null);

  const [open, setOpen] = useState(false);
  const handleClickOpen = () => { setOpen(true); };
  const handleClose = () => { setOpen(false); };

  // Resize error suppression, error is most likely benign
  useEffect(() => {
    const errorListener = (e) => {
      if (e.message && e.message.startsWith('ResizeObserver loop')) {
        const overlayDiv = document.getElementById('webpack-dev-server-client-overlay-div');
        const overlay = document.getElementById('webpack-dev-server-client-overlay');
        if (overlay) {
          overlay.setAttribute('style', 'display: none');
        }
        if (overlayDiv) {
          overlayDiv.setAttribute('style', 'display: none');
        }
      }
    };

    window.addEventListener('error', errorListener);

    const observer = new ResizeObserver((entries) => {
      if (debounceTimeoutRef.current) {
        clearTimeout(debounceTimeoutRef.current);
      }

      debounceTimeoutRef.current = setTimeout(() => {
        requestAnimationFrame(() => { });
      }, 50);
    });

    const el = elementRef.current;
    if (el) {
      observer.observe(el);
    }

    return () => {
      window.removeEventListener('error', errorListener);
      observer.disconnect();
      if (debounceTimeoutRef.current) {
        clearTimeout(debounceTimeoutRef.current);
      }
    };
  }, []);

  return (
    <div style={{ padding: '0rem', textAlign: 'center' }}>

      {/* "original website" although for demo purposes has nothing but a gradient background */}
      <OriginalWebsite />

      {/* Button for the chatbot popup */}
      <Button variant="contained" onClick={handleClickOpen} style={{ position: "fixed", bottom: "20px", right: "20px", padding: "10px 20px" }}>
        Open Chatbot
      </Button>

      {/* Popup contents and styling*/}
      <Dialog
        open={open}
        onClose={handleClose}
        maxWidth="90vw" fullWidth
        PaperProps={{
          sx: {borderRadius: "10px"}
        }}
        
      >
        <DialogTitle id="popup-dialog-title" sx={{backgroundColor: "rgb(229, 228, 226)"}}>McKinley Chatbot</DialogTitle>
        <DialogContent sx={{backgroundColor: "rgb(229, 228, 226)"}}>
          {/* Actual contents of the chatbot */}
          <div
            ref={elementRef}
            style={{
              background: 'linear-gradient(45deg, cyan, blue)',
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              width: "100%",
              minHeight: "100%",
              borderRadius: "10px"
            }}
          >
            <PromptInput />
          </div>
        </DialogContent>
        <DialogActions sx={{backgroundColor: "rgb(229, 228, 226)"}}>
          <Button onClick={handleClose}>Close</Button>
        </DialogActions>
      </Dialog>
    </div>

  );
}


function PromptInput() {

  const buttonStyle3 = {
    minWidth: 200,
    minHeight: '100%',
    backgroundColor: 'rgb(41, 171, 135)',
    border: '1px solid black',
    color: 'white',
    borderRadius: '5px'
  };

  const [val, setVal] = useState('')
  const [outputVal, setOutputVal] = useState('')
  const handleChange = (event) => {
    var value = event.target.value
    setVal(value)
  };

  const [responding, setResponding] = useState(false)

  // for pushing the data to the LLM backend
  const pushFormData = () => {

    const data = new FormData();
    data.append('query', String(val));
    let IP = 'http://127.0.0.1:5050/query' // if just local
    // From now on for flask, make sure you type "flask run --host=0.0.0.0 --port=5050" and not just "flask run"
    // The above should work on your computer running the front and backend, but won't with other connected devices.
    // If you only want to check on your computer, no changes are needed
    // Keep in mind that every time you press enter, there is a delay as a response is generated, each time you press it sends a request so make sure not to use it too much

    // If you want to connect other devices on the network, read carefully
    // I had to use 'http://10.4.38.133:5050/query'
    // You need to look at the On Your Network: http://... and add :5050 (not 5000)
    // For me, for example, it says "On Your Network: http://10.4.38.133:3000"
    // The important part is 10.4.38.133. If we use x to represent this, you should set let IP = 'https://{x}:5050/query'
    // Then you should be able to use other devices on the network.


    fetch(IP, {
      method: 'POST',
      body: data,
    })
      .then(response => response.json())
      .then(result => { console.log("Full backend response:", result); updateOutput(result); })
      .catch(error => console.error(error))
  }

  // Setting the output from the LLM
  const updateOutput = (value) => {

    if (value.indexOf('content') === -1) value = 'Sorry, your request could not be processed.'
    else value = value.slice(value.indexOf('content') + 11, value.indexOf('refusal') - 4);

    // Animation for the LLM output
    if (!responding) {
      setResponding(true)
      let i = 0
      let interval = setInterval(() => {
        i++
        setOutputVal(value.slice(0, i));
        if (i === value.length) {
          clearInterval(interval)
          setResponding(false)
        }
      }, 10)
    }
  }

  // test output function, does not pull from the api
  const updateOutput2 = (value) => {
    if (!responding) {
      setResponding(true)
      let i = 0
      let interval = setInterval(() => {
        i++
        setOutputVal(value.slice(0, i));
        if (i === value.length) {
          clearInterval(interval)
          setResponding(false)
        }
      }, 10)
    }
  }

  // pushes input as ouput (for testing purposes) but 20 times
  const pushFormData2 = () => {
    var testOutput = ""
    for (var i = 0; i < 20; i++) {
      testOutput += val + " ";
    }
    updateOutput2(testOutput);
  }

// all of the actual chatbot content
  return (
    <Box sx={{ display: 'flex', flexDirection: "column", gap: 1, alignItems: "center", paddingTop: "20px", paddingBottom: "20px" }}>
      <div>
        <Box sx={{ display: 'flex', width: '80vw' }}>
          <div style={{ display: 'flex', gap: 5, justifyContent: 'space-between', minWidth: '100%' }}>
            <FormControl sx={{ width: '75vw' }} variant="outlined">
              <InputLabel htmlFor="outlined-adornment-password" style={{ color: 'white' }}>Prompt</InputLabel>
              <OutlinedInput
                value={val}
                autoComplete='off'
                autoCapitalize='off'
                label='Prompt'
                multiline
                sx={{
                  //height: '50px',
                  color: 'white',
                  //minWidth: 300,
                  '.MuiOutlinedInput-notchedOutline': {
                    borderColor: 'white',
                  },
                  '&.Mui-focused .MuiOutlinedInput-notchedOutline': {
                    border: '2px solid rgb(106, 49, 127)'
                  },
                  '&:hover .MuiOutlinedInput-notchedOutline': {
                    border: '3px solid rgb(106, 49, 127)'
                  },
                  '.MuiSvgIcon-root ': {
                    fill: "white !important",
                  },
                }}
                onChange={handleChange}
                id="outlined-adornment-weight"
                endAdornment={<InputAdornment position="middle"><p style={{
                  color: 'white'
                }}></p></InputAdornment>} // used to be ft
                aria-describedby="outlined-weight-helper-text"
                inputProps={{
                  'aria-label': 'weight',
                }}
              />
              {/* <FormHelperText id="outlined-weight-helper-text" style={{
                      color: 'white', minWidth: '150px'
                  }}>{""}</FormHelperText> */}
            </FormControl>
            <Button onClick={() => pushFormData()} style={buttonStyle3} disabled={responding || val.length === 0} className={`enterButton ${(responding || val.length === 0) ? "disabled" : ""}`}>Enter</Button>
            <Button onClick={() => pushFormData2()} style={buttonStyle3} disabled={responding || val.length === 0} className={`enterButton ${(responding || val.length === 0) ? "disabled" : ""}`}>Enter Test</Button>
          </div>
        </Box>
      </div>
      <Box sx={{
        backgroundColor: " rgb(229, 228, 226)",
        borderRadius: "6px",
        padding: "20px",
        boxSizing: "border-box",
        color: "black",
        width: "80vw",
        // hyphens: "auto",
        // wordBreak: "break-word",
        overflowWrap: "break-word"
      }}>
        <p style={{ color: outputVal.length > 0 ? "black" : "gray" }}>{outputVal.length > 0 ? "" + outputVal : "Chatbot response"}</p>
      </Box>
    </Box>
  );
}

const contentDiv = document.getElementById("root");
const gridProps = window.gridProps || {};
const root = ReactDOM.createRoot(contentDiv);
root.render(<ChatBot {...gridProps} />);