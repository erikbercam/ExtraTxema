package com.example.practicaappp;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.app.Service;
import android.content.Intent;
import android.os.Build;
import android.os.CountDownTimer;
import android.os.IBinder;

import androidx.annotation.Nullable;
import androidx.core.app.NotificationCompat;

import java.util.Locale;

/**
 * TimerService: Gestiona el temporizador en segundo plano y la notificación persistente.
 */
public class TimerService extends Service {

    public static final String CHANNEL_ID_FOCUS = "SmartFocusTimerChannel";
    public static final String TIMER_UPDATE_ACTION = "com.example.practicaappp.TIMER_UPDATE";
    
    public static final String ACTION_START_TIMER = "ACTION_START_TIMER";
    public static final String ACTION_STOP_TIMER = "ACTION_STOP_TIMER";
    
    public static final String EXTRA_MINUTES = "extra_minutes";
    public static final String EXTRA_TIME_FORMATTED = "extra_time_formatted";
    public static final String EXTRA_FINISHED = "extra_finished";

    private CountDownTimer countDownTimer;
    private NotificationManager notificationManager;
    private static final int NOTIFICATION_ID = 1;

    @Override
    public void onCreate() {
        super.onCreate();
        notificationManager = (NotificationManager) getSystemService(NOTIFICATION_SERVICE);
        createNotificationChannel();
    }

    @Override
    public int onStartCommand(Intent intent, int flags, int startId) {
        if (intent != null && intent.getAction() != null) {
            String action = intent.getAction();
            
            if (action.equals(ACTION_START_TIMER)) {
                int minutes = intent.getIntExtra(EXTRA_MINUTES, 0);
                startTimer(minutes);
            } else if (action.equals(ACTION_STOP_TIMER)) {
                stopTimer();
            }
        }
        return START_STICKY;
    }

    private void startTimer(int minutes) {
        // Detener cualquier timer previo
        if (countDownTimer != null) {
            countDownTimer.cancel();
        }

        long millisInFuture = minutes * 60 * 1000L;

        // Iniciar el servicio en primer plano inmediatamente
        startForeground(NOTIFICATION_ID, createNotification("Iniciando enfoque..."));

        countDownTimer = new CountDownTimer(millisInFuture, 1000) {
            @Override
            public void onTick(long millisUntilFinished) {
                String timeFormatted = formatTime(millisUntilFinished);
                updateNotification(timeFormatted);
                broadcastUpdate(timeFormatted, false);
            }

            @Override
            public void onFinish() {
                broadcastUpdate("00:00", true);
                stopSelf();
            }
        }.start();
    }

    private void stopTimer() {
        if (countDownTimer != null) {
            countDownTimer.cancel();
        }
        stopForeground(true);
        stopSelf();
    }

    private String formatTime(long millis) {
        int minutes = (int) (millis / 1000) / 60;
        int seconds = (int) (millis / 1000) % 60;
        return String.format(Locale.getDefault(), "%02d:%02d", minutes, seconds);
    }

    private void broadcastUpdate(String timeFormatted, boolean isFinished) {
        Intent intent = new Intent(TIMER_UPDATE_ACTION);
        intent.putExtra(EXTRA_TIME_FORMATTED, timeFormatted);
        intent.putExtra(EXTRA_FINISHED, isFinished);
        sendBroadcast(intent);
    }

    private void createNotificationChannel() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            NotificationChannel channel = new NotificationChannel(
                    CHANNEL_ID_FOCUS,
                    "Smart Focus Timer",
                    NotificationManager.IMPORTANCE_HIGH
            );
            channel.setDescription("Canal para las notificaciones del temporizador de enfoque");
            notificationManager.createNotificationChannel(channel);
        }
    }

    private Notification createNotification(String contentText) {
        // PendingIntent para abrir la Activity al tocar la notificación
        Intent notificationIntent = new Intent(this, MainActivity.class);
        PendingIntent contentPendingIntent = PendingIntent.getActivity(
                this, 0, notificationIntent,
                PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT
        );

        // PendingIntent para el botón "Cancelar"
        Intent stopIntent = new Intent(this, TimerService.class);
        stopIntent.setAction(ACTION_STOP_TIMER);
        PendingIntent stopPendingIntent = PendingIntent.getService(
                this, 1, stopIntent,
                PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT
        );

        return new NotificationCompat.Builder(this, CHANNEL_ID_FOCUS)
                .setContentTitle("Smart Focus Timer")
                .setContentText(contentText)
                .setSmallIcon(android.R.drawable.ic_dialog_info)
                .setOngoing(true) // Notificación persistente
                .setContentIntent(contentPendingIntent)
                .addAction(android.R.drawable.ic_menu_close_clear_cancel, "Cancelar", stopPendingIntent)
                .setPriority(NotificationCompat.PRIORITY_HIGH)
                .build();
    }

    private void updateNotification(String timeFormatted) {
        Notification notification = createNotification("Tiempo restante: " + timeFormatted);
        notificationManager.notify(NOTIFICATION_ID, notification);
    }

    @Nullable
    @Override
    public IBinder onBind(Intent intent) {
        return null;
    }

    @Override
    public void onDestroy() {
        if (countDownTimer != null) {
            countDownTimer.cancel();
        }
        super.onDestroy();
    }
}