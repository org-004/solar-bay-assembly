import sys, numpy as np
f=sys.argv[1]
a=np.genfromtxt(f,skip_header=1,invalid_raise=False)
a=a[a[:,1]>=6]
t=a[:,0]; g=a[:,14]; s=a[:,3]; v=a[:,4]; xe=a[:,15]; enc=a[:,6]
i0=np.where(g<float(sys.argv[2]) if len(sys.argv)>2 else g<0.03)[0][0]
ve=np.gradient(xe,t)
print(" t     part  v_cmd  g_true  x_end-s  enc-s  v_end  end-s(plan gap)")
for i in range(i0,len(a),int(sys.argv[3]) if len(sys.argv)>3 else 40):
    print(f"{t[i]:.3f} {int(a[i,2]):3d} {1e3*v[i]:6.1f} {1e3*g[i]:7.3f} {1e3*(xe[i]-s[i]):7.3f} {1e3*(enc[i]-s[i]):7.3f} {1e3*ve[i]:7.1f} {1e3*(a[i,5]-s[i]):7.3f}")
    if t[i]>t[i0]+0.6: break
