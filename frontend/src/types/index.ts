export interface Variant {
  id: number;
  sku: string;
  title: string;
  price: string;
  inventory_quantity: number;
  color_code?: string;
  options?: {
    option1?: string;
    option2?: string;
    option3?: string;
  };
}

export interface Product {
  id: number;
  title: string;
  vendor: string;
  product_type: string;
  status: string;
  shape_id?: string;
  created_at?: string;
  updated_at?: string;
  variants: Variant[];
}

export interface FlowRun {
  id: number;
  name: string;
  status: string;
  started_at: string;
  completed_at?: string;
  products_processed: number;
  errors: number;
}

export interface MappingRule {
  id: number;
  name: string;
  source_field: string;
  target_field: string;
  transformation: string;
  is_active: boolean;
}

export interface ApiResponse<T> {
  message: string;
  count: number;
  products?: T;
}
