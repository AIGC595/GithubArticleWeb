<script setup>
import { ref, onMounted, computed } from 'vue';
import { marked } from 'marked';
import { getTrending, generateArticle } from '../api';
import { useRouter } from 'vue-router';

const router = useRouter();
const projects = ref([]);
const loading = ref(false);
const generating = ref(false);
const currentLanguage = ref('');
const currentSince = ref('daily');
const selectedProject = ref(null);
const articleContent = ref('');
const rawArticleContent = ref('');
const showModal = ref(false);
const error = ref(null);

const languages = [
  { label: 'All', value: '' },
  { label: 'Python', value: 'python' },
  { label: 'JavaScript', value: 'javascript' },
  { label: 'Go', value: 'go' },
  { label: 'Java', value: 'java' },
  { label: 'C++', value: 'c++' },
  { label: 'Rust', value: 'rust' },
  { label: 'TypeScript', value: 'typescript' },
  { label: 'Vue', value: 'vue' },
];

const periods = [
  { label: 'Today', value: 'daily' },
  { label: 'This Week', value: 'weekly' },
  { label: 'This Month', value: 'monthly' },
];

const fetchProjects = async () => {
  loading.value = true;
  error.value = null;
  try {
    const res = await getTrending(currentLanguage.value, currentSince.value);
    projects.value = res.data;
  } catch (err) {
    console.error(err);
    error.value = "Failed to fetch trending projects. Please check backend connection.";
  } finally {
    loading.value = false;
  }
};

const handleGenerateWithRaw = async (project) => {
  generating.value = true;
  selectedProject.value = project;
  error.value = null;
  try {
    const res = await generateArticle(project, currentLanguage.value, currentSince.value);
    project.is_done = true;
    const routeData = router.resolve({ path: `/edit/${encodeURIComponent(project.name)}` });
    window.open(routeData.href, '_blank');
  } catch (err) {
    console.error(err);
    error.value = "Failed to generate article. Please try again.";
  } finally {
    generating.value = false;
  }
};

const goToEdit = (project) => {
  if (project.is_done) {
    // Navigate to edit page
    const routeData = router.resolve({ path: `/edit/${encodeURIComponent(project.name)}` });
    window.open(routeData.href, '_blank');
  } else {
    handleGenerateWithRaw(project);
  }
};

const closeModal = () => {
  showModal.value = false;
  articleContent.value = '';
  rawArticleContent.value = '';
  selectedProject.value = null;
};

const copyToClipboard = () => {
  if (!rawArticleContent.value) return;
  navigator.clipboard.writeText(rawArticleContent.value)
    .then(() => {
      alert('Markdown copied to clipboard!');
    })
    .catch(err => {
      console.error('Failed to copy: ', err);
    });
};

const goToEditFromModal = () => {
  if (selectedProject.value) {
    closeModal();
    const routeData = router.resolve({ path: `/edit/${encodeURIComponent(selectedProject.value.name)}` });
    window.open(routeData.href, '_blank');
  }
};

onMounted(() => {
  fetchProjects();
});
</script>

<template>
  <div class="min-h-screen bg-[#f5f5f7] font-sans text-[#1d1d1f] pb-20">
    <!-- Header -->
    <header class="sticky top-0 z-30 bg-[#f5f5f7]/80 backdrop-blur-md border-b border-gray-200">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="flex justify-between items-center h-16">
          <div class="flex items-center gap-3">
            <div class="w-8 h-8 bg-black rounded-lg flex items-center justify-center text-white font-bold">G</div>
            <h1 class="text-xl font-semibold tracking-tight">Github Article Generator</h1>
          </div>
          
          <div class="flex items-center gap-4">
            <select v-model="currentLanguage" @change="fetchProjects" 
              class="bg-white/50 border border-gray-200 rounded-lg px-3 py-1.5 text-sm font-medium focus:outline-none focus:ring-2 focus:ring-blue-500 transition-all hover:bg-white cursor-pointer">
              <option v-for="lang in languages" :key="lang.value" :value="lang.value">{{ lang.label }}</option>
            </select>
            
            <select v-model="currentSince" @change="fetchProjects"
              class="bg-white/50 border border-gray-200 rounded-lg px-3 py-1.5 text-sm font-medium focus:outline-none focus:ring-2 focus:ring-blue-500 transition-all hover:bg-white cursor-pointer">
              <option v-for="period in periods" :key="period.value" :value="period.value">{{ period.label }}</option>
            </select>

            <button 
              @click="router.push('/generated')"
              class="px-4 py-1.5 rounded-lg text-sm font-medium bg-white border border-gray-200 hover:bg-gray-50 transition-colors"
            >
              Generated Articles
            </button>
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

      <!-- Project Grid -->
      <div v-else class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        <div v-for="project in projects" :key="project.name" 
          class="bg-white rounded-2xl shadow-sm hover:shadow-md transition-shadow duration-300 overflow-hidden flex flex-col h-full border border-gray-100 group">
          
          <div class="p-6 flex-1 flex flex-col">
            <div class="flex justify-between items-start mb-4">
              <h3 class="text-lg font-bold text-gray-900 break-all leading-tight group-hover:text-blue-600 transition-colors">
                <a :href="project.url" target="_blank" class="hover:underline">{{ project.name }}</a>
              </h3>
              <div class="flex items-center gap-1 text-yellow-500 bg-yellow-50 px-2 py-1 rounded-full text-xs font-medium">
                <svg xmlns="http://www.w3.org/2000/svg" class="h-3 w-3 fill-current" viewBox="0 0 20 20">
                  <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
                </svg>
                {{ project.stars }}
              </div>
            </div>
            
            <p class="text-gray-500 text-sm mb-6 flex-1 line-clamp-3 leading-relaxed">
              {{ project.description }}
            </p>
            
            <div class="flex items-center justify-between mt-auto pt-4 border-t border-gray-50">
              <span class="text-xs font-medium px-2.5 py-1 bg-gray-100 rounded-md text-gray-600">
                {{ project.language || 'Unknown' }}
              </span>
              
              <button 
                @click="goToEdit(project)"
                :disabled="generating && selectedProject?.name !== project.name"
                class="px-4 py-2 rounded-full text-sm font-medium transition-all transform active:scale-95 disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
                :class="project.is_done ? 'bg-white border border-gray-200 text-gray-900 hover:bg-gray-50' : 'bg-black text-white hover:bg-gray-800 shadow-lg shadow-gray-200'"
              >
                <span v-if="generating && selectedProject?.name === project.name" class="flex items-center gap-2">
                  <svg class="animate-spin -ml-1 mr-1 h-4 w-4 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                    <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                    <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                  </svg>
                  Generating...
                </span>
                <span v-else>
                  {{ project.is_done ? 'Edit Article' : 'Generate Article' }}
                </span>
              </button>
            </div>
          </div>
        </div>
      </div>
    </main>

    <!-- Modal (Only for newly generated content) -->
    <div v-if="showModal" class="fixed inset-0 z-50 overflow-y-auto" aria-labelledby="modal-title" role="dialog" aria-modal="true">
      <div class="flex items-end justify-center min-h-screen pt-4 px-4 pb-20 text-center sm:block sm:p-0">
        <!-- Background overlay -->
        <div class="fixed inset-0 bg-gray-500 bg-opacity-75 transition-opacity backdrop-blur-sm" aria-hidden="true" @click="closeModal"></div>

        <!-- Modal panel -->
        <div class="inline-block align-bottom bg-white rounded-2xl text-left overflow-hidden shadow-xl transform transition-all sm:my-8 sm:align-middle sm:max-w-4xl sm:w-full">
          <div class="bg-white px-4 pt-5 pb-4 sm:p-6 sm:pb-4 max-h-[80vh] overflow-y-auto custom-scrollbar">
            <div class="prose prose-lg max-w-none prose-headings:font-bold prose-a:text-blue-600 prose-img:rounded-xl prose-img:shadow-lg" v-html="articleContent"></div>
          </div>
          <div class="bg-gray-50 px-4 py-3 sm:px-6 sm:flex sm:flex-row-reverse border-t border-gray-100">
            <button type="button" class="w-full inline-flex justify-center rounded-xl border border-transparent shadow-sm px-4 py-2 bg-black text-base font-medium text-white hover:bg-gray-800 focus:outline-none sm:ml-3 sm:w-auto sm:text-sm transition-colors" @click="goToEditFromModal">
              Edit Article
            </button>
            <button type="button" class="mt-3 w-full inline-flex justify-center rounded-xl border border-gray-300 shadow-sm px-4 py-2 bg-white text-base font-medium text-gray-700 hover:bg-gray-50 focus:outline-none sm:mt-0 sm:ml-3 sm:w-auto sm:text-sm transition-colors" @click="closeModal">
              Close
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style>
/* Custom Scrollbar for Modal */
.custom-scrollbar::-webkit-scrollbar {
  width: 8px;
}
.custom-scrollbar::-webkit-scrollbar-track {
  background: transparent;
}
.custom-scrollbar::-webkit-scrollbar-thumb {
  background-color: rgba(0, 0, 0, 0.1);
  border-radius: 4px;
}
.custom-scrollbar::-webkit-scrollbar-thumb:hover {
  background-color: rgba(0, 0, 0, 0.2);
}
</style>
