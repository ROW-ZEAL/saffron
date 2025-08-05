import { useSelector } from "react-redux";
import { Navigate } from "react-router-dom";

const RequireAdmin = ({ children }) => {
  const { access_token, user } = useSelector((state) => state.auth);

  // Assuming `user` object contains role data (add this in login reducer if not present)
  return access_token && user?.is_admin ? (
    children
  ) : (
    <Navigate to="/admin-login" replace />
  );
};

export default RequireAdmin;
