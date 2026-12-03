import cv2,numpy as np,sys
fs=sys.argv[2:]; ims=[cv2.resize(cv2.imread('/home/claude/ep3/stills/'+f+'.jpg'),(960,540)) for f in fs]
while len(ims)%2: ims.append(ims[-1]*0)
rows=[np.hstack(ims[i:i+2]) for i in range(0,len(ims),2)]
cv2.imwrite(sys.argv[1],np.vstack(rows))
