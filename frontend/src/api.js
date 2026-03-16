import axios from 'axios';

const api = axios.create({
  baseURL: '/api',
});

export const getTrending = (language, since) => {
  return api.get('/trending', { params: { language, since } });
};

export const generateArticle = (project, language, since) => {
  return api.post('/generate', { project, language, since });
};

export const getArticle = (projectName) => {
  // Encode the project name because it contains '/'
  return api.get(`/article/${encodeURIComponent(projectName)}`);
};

export const updateArticle = (projectName, content) => {
  return api.put(`/article/${encodeURIComponent(projectName)}`, { content });
};

export const regenerateArticle = (projectName) => {
  return api.post(`/regenerate`, { projectName });
};

export const getGeneratedArticles = () => {
  return api.get('/generated');
};
