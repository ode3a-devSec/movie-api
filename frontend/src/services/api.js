const API_KEY = "79988823f2a30605e772ab33202f375b"
const BASE_URL = "https://www.themoviedb.org/3"


export const getPopularMovies = async () => {
    const response = await fetch(`${BASE_URL}/movie/popular?api_key=${API_KEY}`);
};