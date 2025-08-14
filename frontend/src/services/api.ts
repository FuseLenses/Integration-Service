import axios from 'axios';
import { Product, FlowRun, MappingRule, ApiResponse } from '../types';

const API_BASE_URL = 'http://localhost:8001';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const getApiInfo = async (): Promise<any> => {
  try {
    const response = await api.get('/');
    return response.data;
  } catch (error) {
    console.error('Error fetching API info:', error);
    return { message: 'API is running' };
  }
};

export const getProducts = async (): Promise<ApiResponse<Product[]>> => {
  try {
    const response = await api.get('/test-products/');
    return response.data;
  } catch (error) {
    console.error('Error fetching products:', error);
    throw error;
  }
};

export const getFlows = async (): Promise<ApiResponse<FlowRun[]>> => {
  try {
    const response = await api.get('/api/flows/');
    return response.data;
  } catch (error) {
    console.error('Error fetching flows:', error);
    throw error;
  }
};

export const getMappings = async (): Promise<ApiResponse<MappingRule[]>> => {
  try {
    const response = await api.get('/api/mappings/');
    return response.data;
  } catch (error) {
    console.error('Error fetching mappings:', error);
    throw error;
  }
};
