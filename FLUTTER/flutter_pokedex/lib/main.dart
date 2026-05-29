import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'providers/pokedex_provider.dart';
import 'screens/home_screen.dart';

void main() {
  runApp(
    // Configuración del Provider para la gestión de estado global
    ChangeNotifierProvider(
      create: (context) => PokedexProvider(),
      child: const MyApp(),
    ),
  );
}

class MyApp extends StatelessWidget {
  const MyApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'PokeAPI Pokedex',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(seedColor: Colors.red),
        useMaterial3: true,
      ),
      home: const HomeScreen(),
    );
  }
}
