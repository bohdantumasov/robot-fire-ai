"""Image classification only. A classifier does not provide obstacle coordinates."""
class Classifier:
    def __init__(self,model,labels):
        try:from tflite_runtime.interpreter import Interpreter
        except ImportError:from ai_edge_litert.interpreter import Interpreter
        self.interpreter=Interpreter(model_path=str(model));self.interpreter.allocate_tensors();self.labels=labels
    def classify(self,bgr):
        import cv2,numpy as np
        i=self.interpreter.get_input_details()[0];o=self.interpreter.get_output_details()[0];_,h,w,_=i['shape']
        if i['dtype']!=np.float32:raise ValueError('Expected float32 MobileNetV2 with [-1,1] preprocessing')
        rgb=cv2.cvtColor(cv2.resize(bgr,(w,h)),cv2.COLOR_BGR2RGB);x=rgb.astype(np.float32)/127.5-1
        self.interpreter.set_tensor(i['index'],x[None]);self.interpreter.invoke();scores=self.interpreter.get_tensor(o['index'])[0];idx=int(scores.argmax())
        return self.labels[idx],float(scores[idx])
