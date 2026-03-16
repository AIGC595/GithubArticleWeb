<script setup>
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import { getGeneratedArticles, regenerateArticle } from '../api';

const router = useRouter();
const articles = ref([]);
const loading = ref(false);
const error = ref(null);
const regeneratingProject = ref(null);

const fetchArticles = async () => {
  loading.value = true;
  error.value = null;
  try {
    const res = await getGeneratedArticles();
    articles.value = res.data;
  } catch (err) {
    console.error(err);
    error.value = "Failed to fetch generated articles.";
  } finally {
    loading.value = false;
  }
};

const goToEdit = (projectName) => {
  router.push(`/edit/${encodeURIComponent(projectName)}`);
};

const handleRegenerate = async (projectName) => {
  regeneratingProject.value = projectName;
  try {
    await regenerateArticle(projectName);
    goToEdit(projectName);
  } catch (err) {
    console.error(err);
    error.value = "Failed to regenerate article.";
  } finally {
    regeneratingProject.value = null;
  }
};

const goBack = () => {
  router.push('/');
};

onMounted(() => {
  fetchArticles();
});
</script>

<template>
  <div class="min-h-screen bg-[#f5f5f7] font-sans text-[#1d1d1f] pb-20">
    <!-- Header -->
    <header class="sticky top-0 z-30 bg-[#f5f5f7]/80 backdrop-blur-md border-b border-gray-200">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="flex justify-between items-center h-16">
          <div class="flex items-center gap-3">
             <button @click="goBack" class="p-2 hover:bg-gray-200 rounded-full transition-colors mr-2">
                <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5" viewBox="0 0 20 20" fill="currentColor">
                  <path fill-rule="evenodd" d="M9.707 16.707a1 1 0 01-1.414 0l-6-6a1 1 0 010-1.414l6-6a1 1 0 011.414 1.414L5.414 9H17a1 1 0 110 2H5.414l4.293 4.293a1 1 0 010 1.414z" clip-rule="evenodd" />
                </svg>
              </button>
            <div class="w-8 h-8 bg-black rounded-lg flex items-center justify-center text-white font-bold">G</div>
            <h1 class="text-xl font-semibold tracking-tight">Generated Articles</h1>
          </div>
        </div>
      </div>
    </header>

    <!-- Main Content -->
    <main class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      
      <!-- Error Message -->
      <div v-if="error" class="mb-6 p-4 bg-red-50 text-red-600 rounded-xl border border-red-100 flex items-center gap-3">
        <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5" viewBox="0 0 20 20" fill="currentColor">
          <path fill-rule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7 4a1 1 0 11-2 0 1 1 0 012 0zm-1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z" clip-rule="evenodd" />
        </svg>
        {{ error }}
      </div>

      <!-- Loading State -->
      <div v-if="loading" class="flex justify-center items-center py-20">
        <div class="animate-spin rounded-full h-8 w-8 border-b-2 border-gray-900"></div>
      </div>

      <!-- Empty State -->
      <div v-else-if="articles.length === 0" class="text-center py-20 text-gray-500">
        No generated articles found.
      </div>

      <!-- Articles List -->
      <div v-else class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        <div v-for="article in articles" :key="article.name" 
          class="bg-white rounded-2xl shadow-sm hover:shadow-md transition-shadow duration-300 overflow-hidden flex flex-col border border-gray-100 group cursor-pointer"
          @click="goToEdit(article.name)"
        >
          <div class="p-6 flex items-center justify-between">
            <div class="flex-1 min-w-0">
               <h3 class="text-lg font-bold text-gray-900 break-all leading-tight group-hover:text-blue-600 transition-colors truncate">
                {{ article.name }}
              </h3>
              <p class="text-sm text-gray-500 mt-1 truncate">{{ article.url }}</p>
            </div>
            <div class="flex items-center gap-3">
              <button 
                @click.stop="handleRegenerate(article.name)"
                :disabled="regeneratingProject === article.name"
                class="p-2 rounded-full hover:bg-gray-100 text-gray-400 hover:text-blue-600 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                title="Regenerate Article"
              >
                <svg v-if="regeneratingProject === article.name" class="animate-spin h-5 w-5" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                  <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                  <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                </svg>
                <svg v-else xmlns="http://www.w3.org/2000/svg" class="h-5 w-5" viewBox="0 0 20 20" fill="currentColor">
                  <path fill-rule="evenodd" d="M4 2a1 1 0 011 1v2.101a7.002 7.002 0 0111.601 2.566 1 1 0 11-1.885.666A5.002 5.002 0 005.999 7H9a1 1 0 010 2H4a1 1 0 01-1-1V3a1 1 0 011-1zm.008 9.057a1 1 0 011.276.61A5.002 5.002 0 0014.001 13H11a1 1 0 110-2h5a1 1 0 011 1v5a1 1 0 11-2 0v-2.101a7.002 7.002 0 01-11.601-2.566 1 1 0 01.61-1.276z" clip-rule="evenodd" />
                </svg>
              </button>
               <svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5 text-gray-400 group-hover:text-blue-500 transition-colors" viewBox="0 0 20 20" fill="currentColor">
                  <path fill-rule="evenodd" d="M7.293 14.707a1 1 0 010-1.414L10.586 10 7.293 6.707a1 1 0 011.414-1.414l4 4a1 1 0 010 1.414l-4 4a1 1 0 01-1.414 0z" clip-rule="evenodd" />
                </svg>
            </div>
          </div>
        </div>
      </div>
    </main>
  </div>
</template>
