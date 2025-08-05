export interface PostResponse {
  id: string;
  userId: number;
  deletedDate: string | null;
  title: string;
  content: string;
};

export interface UserResponse {
  id: number;
  username: string;
  email: string;
  role: string;
  lastLogin: string;
  preferences: Record<string, string | number | boolean>;
  posts: PostResponse[];
};

