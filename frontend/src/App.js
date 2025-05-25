import React, { useState, useRef } from 'react';
import {
  Box,
  Container,
  Typography,
  TextField,
  Button,
  Paper,
  IconButton,
  Fade,
  useTheme,
} from '@mui/material';
import SendIcon from '@mui/icons-material/Send';
import DeleteIcon from '@mui/icons-material/Delete';
import { styled } from '@mui/material/styles';

const MessageContainer = styled(Paper)(({ theme }) => ({
  padding: theme.spacing(2),
  marginBottom: theme.spacing(2),
  borderRadius: theme.shape.borderRadius,
  maxWidth: '80%',
  wordBreak: 'break-word',
}));

const UserMessage = styled(MessageContainer)(({ theme }) => ({
  marginLeft: 'auto',
  backgroundColor: theme.palette.primary.main,
  color: theme.palette.primary.contrastText,
}));

const BotMessage = styled(MessageContainer)(({ theme }) => ({
  marginRight: 'auto',
  backgroundColor: theme.palette.background.paper,
  border: `1px solid ${theme.palette.divider}`,
}));

const ChatContainer = styled(Box)(({ theme }) => ({
  height: 'calc(100vh - 200px)',
  overflowY: 'auto',
  padding: theme.spacing(2),
  display: 'flex',
  flexDirection: 'column',
  gap: theme.spacing(2),
  '&::-webkit-scrollbar': {
    width: '8px',
  },
  '&::-webkit-scrollbar-track': {
    background: theme.palette.background.default,
  },
  '&::-webkit-scrollbar-thumb': {
    background: theme.palette.primary.light,
    borderRadius: '4px',
  },
}));

function App() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const chatEndRef = useRef(null);
  const theme = useTheme();

  const scrollToBottom = () => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const handleSend = async () => {
    if (!input.trim()) return;

    const newMessage = { text: input, sender: 'user' };
    setMessages(prev => [...prev, newMessage]);
    setInput('');
    setIsLoading(true);

    try {
      const formData = new FormData();
      formData.append('query', input);

      const response = await fetch('nphttp://127.0.0.1:5050/query', {
        method: 'POST',
        body: formData,
      });

      const result = await response.json();
      let botResponse = 'Sorry, your request could not be processed.';

      if (result.indexOf('content') !== -1) {
        botResponse = result.slice(
          result.indexOf('content') + 11,
          result.indexOf('refusal') - 4
        );
      }

      setMessages(prev => [...prev, { text: botResponse, sender: 'bot' }]);
    } catch (error) {
      console.error('Error:', error);
      setMessages(prev => [
        ...prev,
        { text: 'Sorry, an error occurred.', sender: 'bot' },
      ]);
    } finally {
      setIsLoading(false);
      scrollToBottom();
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const clearChat = () => {
    setMessages([]);
  };

  return (
    <Container maxWidth="md" sx={{ height: '100vh', py: 3 }}>
      <Paper
        elevation={3}
        sx={{
          height: '100%',
          display: 'flex',
          flexDirection: 'column',
          borderRadius: 2,
          overflow: 'hidden',
        }}
      >
        <Box
          sx={{
            p: 2,
            borderBottom: 1,
            borderColor: 'divider',
            backgroundColor: theme.palette.primary.main,
            color: 'white',
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
          }}
        >
          <Typography variant="h6" component="h1">
          McKinley Health Assistant
          </Typography>
          <IconButton
            onClick={clearChat}
            sx={{ color: 'white' }}
            title="Clear chat"
          >
            <DeleteIcon />
          </IconButton>
        </Box>

        <ChatContainer>
          {messages.map((message, index) => (
            <Fade in={true} key={index}>
              {message.sender === 'user' ? (
                <UserMessage>
                  <Typography>{message.text}</Typography>
                </UserMessage>
              ) : (
                <BotMessage>
                  <Typography>{message.text}</Typography>
                </BotMessage>
              )}
            </Fade>
          ))}
          {isLoading && (
            <BotMessage sx={{ display: 'inline-flex', gap: 1 }}>
              <Typography>Thinking</Typography>
              <Typography sx={{ animation: 'ellipsis 1.5s infinite' }}>...</Typography>
            </BotMessage>
          )}
          <div ref={chatEndRef} />
        </ChatContainer>

        <Box
          sx={{
            p: 2,
            borderTop: 1,
            borderColor: 'divider',
            backgroundColor: theme.palette.background.paper,
            display: 'flex',
            gap: 1,
          }}
        >
          <TextField
            fullWidth
            multiline
            maxRows={4}
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Type your message..."
            variant="outlined"
            sx={{
              '& .MuiOutlinedInput-root': {
                borderRadius: 2,
              },
            }}
          />
          <Button
            variant="contained"
            onClick={handleSend}
            disabled={!input.trim() || isLoading}
            sx={{
              minWidth: 'auto',
              px: 3,
            }}
          >
            <SendIcon />
          </Button>
        </Box>
      </Paper>
    </Container>
  );
}

export default App; 