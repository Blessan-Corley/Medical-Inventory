import tensorflow as tf
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras import layers, models
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint
import numpy as np
import cv2
import os
from pathlib import Path
import sys
sys.path.append(str(Path(__file__).parent.parent))
from config import *

class MedicineDetector:
    def __init__(self, num_classes=20):
        self.num_classes = num_classes
        self.model = None
        self.class_names = MEDICINE_CLASSES[:num_classes]
        
    def build_model(self):
        """Build transfer learning model"""
        base_model = MobileNetV2(
            input_shape=(224, 224, 3),
            include_top=False,
            weights='imagenet'
        )
        base_model.trainable = False
        
        inputs = tf.keras.Input(shape=(224, 224, 3))
        x = base_model(inputs, training=False)
        x = layers.GlobalAveragePooling2D()(x)
        x = layers.Dense(256, activation='relu')(x)
        x = layers.Dropout(0.5)(x)
        x = layers.Dense(128, activation='relu')(x)
        x = layers.Dropout(0.3)(x)
        outputs = layers.Dense(self.num_classes, activation='softmax')(x)
        
        self.model = models.Model(inputs, outputs)
        
        self.model.compile(
            optimizer=tf.keras.optimizers.Adam(learning_rate=0.001),
            loss='categorical_crossentropy',
            metrics=['accuracy']
        )
        
        return self.model
    
    def prepare_data(self, data_dir):
        """Prepare data generators"""
        train_datagen = ImageDataGenerator(
            rescale=1./255,
            rotation_range=20,
            width_shift_range=0.2,
            height_shift_range=0.2,
            horizontal_flip=True,
            zoom_range=0.2,
            brightness_range=[0.8, 1.2],
            validation_split=0.2
        )
        
        train_generator = train_datagen.flow_from_directory(
            data_dir,
            target_size=IMAGE_SIZE,
            batch_size=BATCH_SIZE,
            class_mode='categorical',
            subset='training'
        )
        
        val_generator = train_datagen.flow_from_directory(
            data_dir,
            target_size=IMAGE_SIZE,
            batch_size=BATCH_SIZE,
            class_mode='categorical',
            subset='validation'
        )
        
        self.class_names = list(train_generator.class_indices.keys())
        return train_generator, val_generator
    
    def train(self, train_gen, val_gen, epochs=EPOCHS):
        """Train the model"""
        callbacks = [
            EarlyStopping(monitor='val_loss', patience=10, restore_best_weights=True),
            ModelCheckpoint(
                str(MODELS_DIR / 'medicine_detector_best.h5'),
                monitor='val_accuracy',
                save_best_only=True
            )
        ]
        
        history = self.model.fit(
            train_gen,
            validation_data=val_gen,
            epochs=epochs,
            callbacks=callbacks
        )
        
        return history
    
    def save_model(self, path=None):
        """Save trained model"""
        if path is None:
            path = MODELS_DIR / 'medicine_detector.h5'
        self.model.save(str(path))
        
        # Save class names
        with open(MODELS_DIR / 'class_names.txt', 'w') as f:
            f.write('\n'.join(self.class_names))
    
    def load_model(self, path=None):
        """Load trained model"""
        if path is None:
            path = MODELS_DIR / 'medicine_detector.h5'
        
        self.model = tf.keras.models.load_model(str(path))
        
        # Load class names
        with open(MODELS_DIR / 'class_names.txt', 'r') as f:
            self.class_names = f.read().strip().split('\n')
        
        self.num_classes = len(self.class_names)
    
    def preprocess_image(self, image):
        """Preprocess image for prediction"""
        if isinstance(image, str):
            image = cv2.imread(image)
            image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        image = cv2.resize(image, IMAGE_SIZE)
        image = image.astype('float32') / 255.0
        image = np.expand_dims(image, axis=0)
        
        return image
    
    def predict(self, image):
        """Predict medicine from image"""
        processed_image = self.preprocess_image(image)
        predictions = self.model.predict(processed_image, verbose=0)
        
        predicted_class_idx = np.argmax(predictions[0])
        confidence = predictions[0][predicted_class_idx]
        predicted_class = self.class_names[predicted_class_idx]
        
        # Get top 3 predictions
        top_3_idx = np.argsort(predictions[0])[-3:][::-1]
        top_3 = [(self.class_names[idx], predictions[0][idx]) for idx in top_3_idx]
        
        return {
            'medicine': predicted_class,
            'confidence': float(confidence),
            'top_3': top_3
        }