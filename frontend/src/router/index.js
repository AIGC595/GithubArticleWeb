import { createRouter, createWebHistory } from 'vue-router';
import Home from '../views/Home.vue';
import ArticleEdit from '../views/ArticleEdit.vue';
import GeneratedArticles from '../views/GeneratedArticles.vue';

const routes = [
  {
    path: '/',
    name: 'Home',
    component: Home,
  },
  {
    path: '/generated',
    name: 'GeneratedArticles',
    component: GeneratedArticles,
  },
  {
    path: '/edit/:projectName',
    name: 'ArticleEdit',
    component: ArticleEdit,
  },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

export default router;
