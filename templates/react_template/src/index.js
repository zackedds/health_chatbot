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
import { useState, useEffect } from 'react'

import Box from '@mui/material/Box'
import Button from '@mui/material/Button'
import OutlinedInput from '@mui/material/OutlinedInput'
import InputAdornment from '@mui/material/InputAdornment'
import FormControl from "@mui/material/FormControl"
import InputLabel from "@mui/material/InputLabel"


class ExampleLayout extends React.Component {

  render() {
    return (

      <div style={{ background: "lightblue", display: "flex", alignItems: "center", width: "100vw", height: "100vh", justifyContent: "center" }}>
        <br />
        <br />
        <PromptInput />
      </div>
    );
  }
}

function handleTransfer(query) {
  fetch('/query', {
      method: 'POST',
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({"query": count})
  }).then(() => {
      console.log("POST: " + count)
  })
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

  useEffect(() => {
    fetch("http://localhost:5000/response")
      .then(response => response.json())
      .then(data => setMessages(data.messages))
      .catch(error => console.error("Error fetching messages:", error));
  }, []);

  const pushFormData = () => { 
    setOutputVal(val);
    fetch("http://localhost:5000/query", {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({ message: val })
    })
    .then(response => response.json())
    .then(data => setMessages(data.messages))
    .catch(error => console.error("Error sending message:", error));
  }

  return (
    <div>
      <Box sx={{ display: 'flex' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', minWidth: '100%' }}>
          <FormControl sx={{ width: '50ch' }} variant="outlined">
            <InputLabel htmlFor="outlined-adornment-password" style={{ color: 'white' }}>Prompt</InputLabel>
            <OutlinedInput
              value={val}
              autoComplete='off'
              autoCapitalize='off'
              label='Prompt'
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
          <Button onClick={() => pushFormData()} style={buttonStyle3}>Enter</Button>
        </div>
      </Box>
      <Box><p>{"Output: " + outputVal}</p></Box>
    </div>
  );
}

const contentDiv = document.getElementById("root");
const gridProps = window.gridProps || {};
ReactDOM.render(React.createElement(ExampleLayout, gridProps), contentDiv);