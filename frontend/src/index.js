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
import ReactDOM from "react-dom";
import {useState} from 'react'

import Box from '@mui/material/Box'
import Button from '@mui/material/Button'
import OutlinedInput from '@mui/material/OutlinedInput'
import InputAdornment from '@mui/material/InputAdornment'
import FormControl from "@mui/material/FormControl"
import InputLabel from "@mui/material/InputLabel"

import "../src/styles.css"

window.addEventListener(
  'error',
  (event) => {
    if (
      event.message &&
      (event.message.includes('ResizeObserver loop limit exceeded')) || 
      event.message.includes('ResizeObserver loop completed')) 
    {
      event.stopImmediatePropagation();
    }
  },
  true
);

function ChatBot() {
  return (
    <div
      style={{
        background: "lightblue",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        width: "100%",
        minHeight: "100vh",
      }}
    >
      <br />
      <br />
      <PromptInput/>
    </div>
  );
}

function PromptInput() {

  // const [showPassword, setShowPassword] = React.useState(false);

  // const handleClickShowPassword = () => setShowPassword((show) => !show);

  // const handleMouseDownPassword = (event) => {
  //   event.preventDefault();
  // }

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

  const pushFormData = () => {

    const data = new FormData();
    data.append('query', String(val));
    fetch('http://127.0.0.1:5000/query', {
      method: 'POST',
      body: data,
    })
      .then(response => response.json())
      .then(result => console.log(result))
      .catch(error => console.error(error));

    if (!responding) {
      setResponding(true)
      let i = 0
      let value = val
      for (var j = 0; j < 19; j++) {
        value += '\n' + val
      }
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
        hyphens: "auto",
        wordBreak: "break-word",
        overflowWrap: "break-word"
      }}>
        <p>{"Output (20 repeats): " + outputVal}</p>
      </Box>
    </Box>
  );
}

const contentDiv = document.getElementById("root");
const gridProps = window.gridProps || {};
const root = ReactDOM.createRoot(contentDiv);
root.render(<ChatBot {...gridProps} />);