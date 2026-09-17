import 'package:flutter/material.dart';

void main() {
  runApp(const EcoLinkApp());
}

class EcoLinkApp extends StatelessWidget {
  const EcoLinkApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      debugShowCheckedModeBanner: false,
      title: 'Eco-Link',
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(
          seedColor: Colors.green,
        ),
        useMaterial3: true,
      ),
      home: const HomePage(),
    );
  }
}

class HomePage extends StatelessWidget {
  const HomePage({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text(
          'Eco-Link',
          style: TextStyle(
            fontWeight: FontWeight.bold,
          ),
        ),
        centerTitle: false,
      ),

      body: SingleChildScrollView(
        padding: const EdgeInsets.all(20),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [

            // Welcome section
            const Text(
              'Keep your surroundings clean 🌱',
              style: TextStyle(
                fontSize: 26,
                fontWeight: FontWeight.bold,
              ),
            ),

            const SizedBox(height: 8),

            Text(
              'Report waste near you and help connect it '
              'with the right collection and recycling channel.',
              style: TextStyle(
                fontSize: 16,
                color: Colors.grey[700],
              ),
            ),

            const SizedBox(height: 30),

            // Report Waste button
            SizedBox(
              width: double.infinity,
              height: 55,
              child: ElevatedButton.icon(
                onPressed: () {
                  // We will build the reporting screen here.
                },
                icon: const Icon(Icons.camera_alt),
                label: const Text(
                  'Report Waste',
                  style: TextStyle(fontSize: 17),
                ),
              ),
            ),

            const SizedBox(height: 25),

            const Text(
              'Your Activity',
              style: TextStyle(
                fontSize: 20,
                fontWeight: FontWeight.bold,
              ),
            ),

            const SizedBox(height: 15),

            // Activity cards
            Row(
              children: [
                Expanded(
                  child: _ActivityCard(
                    icon: Icons.report,
                    title: 'Reports',
                    value: '0',
                  ),
                ),

                const SizedBox(width: 12),

                Expanded(
                  child: _ActivityCard(
                    icon: Icons.recycling,
                    title: 'Recycled',
                    value: '0',
                  ),
                ),
              ],
            ),

            const SizedBox(height: 30),

            const Text(
              'How Eco-Link Works',
              style: TextStyle(
                fontSize: 20,
                fontWeight: FontWeight.bold,
              ),
            ),

            const SizedBox(height: 15),

            _StepCard(
              number: '1',
              icon: Icons.camera_alt,
              title: 'Report',
              description: 'Take a photo of waste and submit its location.',
            ),

            _StepCard(
              number: '2',
              icon: Icons.psychology,
              title: 'AI Analysis',
              description: 'AI identifies the type and severity of the waste.',
            ),

            _StepCard(
              number: '3',
              icon: Icons.local_shipping,
              title: 'Collection',
              description: 'A registered waste collector handles the request.',
            ),

            _StepCard(
              number: '4',
              icon: Icons.recycling,
              title: 'Recycle',
              description: 'Waste is directed to the appropriate recycling channel.',
            ),
          ],
        ),
      ),
    );
  }
}

class _ActivityCard extends StatelessWidget {
  final IconData icon;
  final String title;
  final String value;

  const _ActivityCard({
    required this.icon,
    required this.title,
    required this.value,
  });

  @override
  Widget build(BuildContext context) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(18),
        child: Column(
          children: [
            Icon(
              icon,
              size: 32,
              color: Colors.green,
            ),

            const SizedBox(height: 8),

            Text(
              value,
              style: const TextStyle(
                fontSize: 24,
                fontWeight: FontWeight.bold,
              ),
            ),

            Text(title),
          ],
        ),
      ),
    );
  }
}

class _StepCard extends StatelessWidget {
  final String number;
  final IconData icon;
  final String title;
  final String description;

  const _StepCard({
    required this.number,
    required this.icon,
    required this.title,
    required this.description,
  });

  @override
  Widget build(BuildContext context) {
    return Card(
      margin: const EdgeInsets.only(bottom: 10),
      child: ListTile(
        leading: CircleAvatar(
          child: Text(number),
        ),
        title: Row(
          children: [
            Icon(icon, size: 20),
            const SizedBox(width: 8),
            Text(
              title,
              style: const TextStyle(
                fontWeight: FontWeight.bold,
              ),
            ),
          ],
        ),
        subtitle: Text(description),
      ),
    );
  }
}