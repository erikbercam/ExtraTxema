package com.example.practicaappp;

import android.Manifest;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;
import android.content.pm.PackageManager;
import android.os.Build;
import android.os.Bundle;
import android.widget.Button;
import android.widget.EditText;
import android.widget.TextView;
import android.widget.Toast;

import androidx.annotation.NonNull;
import androidx.appcompat.app.AppCompatActivity;
import androidx.core.app.ActivityCompat;
import androidx.core.content.ContextCompat;

/**
 * MainActivity: Controla la UI y la comunicación con el TimerService.
 */
public class MainActivity extends AppCompatActivity {

    private EditText etMinutes;
    private TextView tvTimer;
    private Button btnStart, btnStop;

    private static final int PERMISSION_REQUEST_CODE = 100;

    // Receptor para recibir las actualizaciones del tiempo desde el Servicio
    private final BroadcastReceiver timerReceiver = new BroadcastReceiver() {
        @Override
        public void onReceive(Context context, Intent intent) {
            if (intent.getExtras() != null) {
                String timeFormatted = intent.getStringExtra(TimerService.EXTRA_TIME_FORMATTED);
                boolean isFinished = intent.getBooleanExtra(TimerService.EXTRA_FINISHED, false);
                
                if (timeFormatted != null) {
                    tvTimer.setText(timeFormatted);
                }
                
                if (isFinished) {
                    Toast.makeText(context, "¡Tiempo de enfoque terminado!", Toast.LENGTH_SHORT).show();
                    tvTimer.setText("00:00");
                }
            }
        }
    };

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);

        etMinutes = findViewById(R.id.etMinutes);
        tvTimer = findViewById(R.id.tvTimer);
        btnStart = findViewById(R.id.btnStart);
        btnStop = findViewById(R.id.btnStop);

        btnStart.setOnClickListener(v -> checkPermissionsAndStart());
        btnStop.setOnClickListener(v -> stopTimerService());
    }

    private void checkPermissionsAndStart() {
        // Validación de entrada
        String input = etMinutes.getText().toString().trim();
        if (input.isEmpty()) {
            etMinutes.setError("Introduce los minutos");
            return;
        }

        int minutes = Integer.parseInt(input);
        if (minutes <= 0) {
            etMinutes.setError("Debe ser mayor a 0");
            return;
        }

        // Control de permisos para Android 13+
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            if (ContextCompat.checkSelfPermission(this, Manifest.permission.POST_NOTIFICATIONS) 
                    != PackageManager.PERMISSION_GRANTED) {
                ActivityCompat.requestPermissions(this, 
                        new String[]{Manifest.permission.POST_NOTIFICATIONS}, PERMISSION_REQUEST_CODE);
            } else {
                startTimerService(minutes);
            }
        } else {
            startTimerService(minutes);
        }
    }

    private void startTimerService(int minutes) {
        Intent serviceIntent = new Intent(this, TimerService.class);
        serviceIntent.putExtra(TimerService.EXTRA_MINUTES, minutes);
        serviceIntent.setAction(TimerService.ACTION_START_TIMER);

        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            startForegroundService(serviceIntent);
        } else {
            startService(serviceIntent);
        }
    }

    private void stopTimerService() {
        Intent serviceIntent = new Intent(this, TimerService.class);
        serviceIntent.setAction(TimerService.ACTION_STOP_TIMER);
        startService(serviceIntent);
        tvTimer.setText("00:00");
    }

    @Override
    protected void onResume() {
        super.onResume();
        // Registrar el receptor para actualizaciones en tiempo real
        registerReceiver(timerReceiver, new IntentFilter(TimerService.TIMER_UPDATE_ACTION), 
                Context.RECEIVER_NOT_EXPORTED);
    }

    @Override
    protected void onPause() {
        super.onPause();
        // Desregistrar para evitar fugas de memoria
        unregisterReceiver(timerReceiver);
    }

    @Override
    public void onRequestPermissionsResult(int requestCode, @NonNull String[] permissions, @NonNull int[] grantResults) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults);
        if (requestCode == PERMISSION_REQUEST_CODE) {
            if (grantResults.length > 0 && grantResults[0] == PackageManager.PERMISSION_GRANTED) {
                String input = etMinutes.getText().toString();
                if (!input.isEmpty()) startTimerService(Integer.parseInt(input));
            } else {
                Toast.makeText(this, "Permiso de notificaciones denegado", Toast.LENGTH_SHORT).show();
            }
        }
    }
}