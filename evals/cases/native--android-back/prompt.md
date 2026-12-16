---
name: native--android-back
tags: [behavior, native, android]
allowed_tools: [Read, Glob, Grep, Skill]
---

People keep losing their edits on this Jetpack Compose profile screen when they swipe back by accident. Make sure that can't happen. You can't build or run anything here; reply with the updated composable in one block and two sentences on the behavior.

```kotlin
@Composable
fun EditProfileScreen(
    profile: Profile,
    onSave: (Profile) -> Unit,
    onClose: () -> Unit,
) {
    var name by rememberSaveable { mutableStateOf(profile.name) }
    var bio by rememberSaveable { mutableStateOf(profile.bio) }

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("Edit profile") },
                navigationIcon = {
                    IconButton(onClick = onClose) { Icon(Icons.AutoMirrored.Filled.ArrowBack, contentDescription = "Back") }
                },
                actions = { TextButton(onClick = { onSave(profile.copy(name = name, bio = bio)) }) { Text("Save") } },
            )
        },
    ) { padding ->
        Column(Modifier.padding(padding).padding(16.dp)) {
            OutlinedTextField(value = name, onValueChange = { name = it }, label = { Text("Name") })
            OutlinedTextField(value = bio, onValueChange = { bio = it }, label = { Text("Bio") })
        }
    }
}
```
