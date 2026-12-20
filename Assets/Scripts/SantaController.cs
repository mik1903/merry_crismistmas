using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;
using System.Collections.Generic;

public class SantaController : MonoBehaviour
{
    [Header("Movement Settings")]
    public float moveSpeed = 3f;
    public float verticalSpeed = 5f;
    public SimpleJoystick joystick;

    private float originalMoveSpeed;

    [Header("Gift Settings")]
    public GameObject giftPrefab;
    public Transform dropPoint;
    [Range(0.01f, 2.0f)] public float minGiftScale = 0.2f;
    [Range(0.01f, 2.0f)] public float maxGiftScale = 0.3f;

    [Header("Audio Settings")]
    public AudioSource loopSource; // Dedicated for sleigh loop
    public AudioSource sfxSource;  // Dedicated for one-shot SFX
    public AudioClip startClip;
    public AudioClip loopClip;
    public AudioClip dropClip;
    public AudioClip crashClip; // New sound for hitting obstacles
    public AudioClip shockClip; // New sound for hitting dark clouds

    [Header("Animation Settings")]
    public Animator santaAnimator;
    private static readonly int DropAnimation = Animator.StringToHash("Base Layer.SantaGiftDrop");
    public string shockTriggerName = "Shock";
    public float shockLimitDuration = 1f; // How long to wait before Game Over screen
    private bool isHandlingGameOver = false;
    private float baseVerticalSpeed;

    private Rigidbody2D flightBody;
    private float verticalInput;
    private bool dropRequested;
    private readonly List<RaycastResult> pointerHits = new List<RaycastResult>();

    private bool FlightPaused =>
        Time.timeScale <= 0f ||
        (GameManager.Instance != null && (GameManager.Instance.IsPaused || GameManager.Instance.IsGameOver));


    void Start()
    {
        flightBody = GetComponent<Rigidbody2D>();
        baseVerticalSpeed = verticalSpeed;
        originalMoveSpeed = moveSpeed;

        // Load sensitivity from PlayerPrefs
        float sensitivity = PlayerPrefs.GetFloat("Sensitivity", 1.0f);
        verticalSpeed = baseVerticalSpeed * sensitivity;

        // Sync audio volumes with AudioManager instead of loading directly from PlayerPrefs
        SyncAudioVolumes();

        Debug.Log($"[SantaController] Loaded - Sensitivity: {sensitivity}");

        if (loopSource != null)
        {
            // Play start sound once on SFX source if possible
            if (startClip != null && sfxSource != null)
            {
                sfxSource.PlayOneShot(startClip);
            }
            else if (startClip != null)
            {
                loopSource.PlayOneShot(startClip);
            }

            // Play loop sound
            if (loopClip != null)
            {
                loopSource.clip = loopClip;
                loopSource.loop = true;
                loopSource.PlayDelayed(startClip != null ? startClip.length : 0);
            }
        }
    }

    // Sync audio source volumes with AudioManager
    void SyncAudioVolumes()
    {
        float sfxVolume = PlayerPrefs.GetFloat("SFXVolume", 0.7f);
        
        if (loopSource != null)
        {
            loopSource.volume = sfxVolume;
        }
        if (sfxSource != null)
        {
            sfxSource.volume = sfxVolume;
        }
        
        Debug.Log($"[SantaController] Synced audio volumes - SFX Volume: {sfxVolume}");
    }

    private float audioSyncTimer = 0f;
    private const float AUDIO_SYNC_INTERVAL = 0.5f; // Check every 0.5 seconds

    void Update()
    {
        if (FlightPaused)
        {
            verticalInput = 0f;
            dropRequested = false;
            return;
        }

        float touchSteer = joystick != null ? joystick.Vertical : 0f;
        verticalInput = isHandlingGameOver ? 0f :
            (Mathf.Abs(touchSteer) > 0.1f ? touchSteer : Input.GetAxisRaw("Vertical"));
        if (Mathf.Abs(verticalInput) <= 0.1f)
            verticalInput = 0f;

        audioSyncTimer += Time.deltaTime;
        if (audioSyncTimer >= AUDIO_SYNC_INTERVAL)
        {
            SyncAudioVolumes();
            audioSyncTimer = 0f;
        }

        if (isHandlingGameOver ||
            (TutorialManager.Instance != null && TutorialManager.Instance.BlocksGameplayInput))
            return;

        // Unity can emulate mouse clicks with touches; handle physical input only once.
        if (Input.touchCount > 0)
        {
            foreach (Touch touch in Input.touches)
            {
                if (touch.phase == TouchPhase.Began && IsDropPointer(touch.position, touch.fingerId))
                {
                    dropRequested = true;
                    break;
                }
            }
        }
        else if (Input.GetMouseButtonDown(0) && IsDropPointer(Input.mousePosition, -1))
            dropRequested = true;

        if (Input.GetKeyDown(KeyCode.Space))
            dropRequested = true;
    }

    void FixedUpdate()
    {
        if (FlightPaused) return;

        // Physics owns the flight step. Tilting never steers the forward axis.
        float steer = isHandlingGameOver ? 0f : verticalInput;
        Vector2 velocity = new Vector2(moveSpeed, steer * verticalSpeed);
        float currentAngle = flightBody != null ? flightBody.rotation : transform.eulerAngles.z;
        float angle = Mathf.LerpAngle(currentAngle, steer * 30f, 1f - Mathf.Exp(-5f * Time.fixedDeltaTime));

        if (flightBody != null)
        {
            flightBody.velocity = velocity;
            flightBody.MoveRotation(angle);
        }
        else
        {
            transform.position += (Vector3)(velocity * Time.fixedDeltaTime);
            transform.rotation = Quaternion.Euler(0f, 0f, angle);
        }

        CheckBounds();

        if (dropRequested)
        {
            dropRequested = false;
            if (!isHandlingGameOver && !FlightPaused &&
                (TutorialManager.Instance == null || !TutorialManager.Instance.BlocksGameplayInput))
                DropGift();
        }
    }

    private float outOfBoundsTimer = 0f;
    public float maxOutOfBoundsTime = 2f;

    private void CheckBounds()
    {
        if (Camera.main != null)
        {
            Vector3 viewportPos = Camera.main.WorldToViewportPoint(transform.position);
            
            // Check if Santa is outside the vertical viewport (too high or too low)
            bool isOffScreen = viewportPos.y > 1.05f || viewportPos.y < -0.05f;

            if (isOffScreen)
            {
                outOfBoundsTimer += Time.fixedDeltaTime;
                if (outOfBoundsTimer > maxOutOfBoundsTime)
                {
                    Debug.Log($"[DIAGNOSTICS] Santa stayed out of viewport (Y: {viewportPos.y}) for > {maxOutOfBoundsTime}s! Game Over.");
                    if (loopSource != null) loopSource.Stop();
                    GameOver();
                }
            }
            else
            {
                // Reset timer if back in safe zone
                outOfBoundsTimer = 0f;
            }
        }
    }
    
    // Detect collision with Obstacles (Trees/Houses)
    private void OnTriggerEnter2D(Collider2D other)
    {
       HandleCollision(other.gameObject);
    }

    private void OnCollisionEnter2D(Collision2D collision)
    {
        HandleCollision(collision.gameObject);
    }

    private void HandleCollision(GameObject hitObject)
    {
        if (isHandlingGameOver) return; // Prevent double triggering

        string tag = hitObject.tag;
        string name = hitObject.name;

        // 1. Filter out non-deadly/collectible items to keep logs clean
        if (tag == "Gift" || tag == "Coin" || name.Contains("Coin") || tag == "Ground" || tag == "Tree" || tag == "House" || tag == "Chimney" || tag == "Obstacle")
        {
            // The user requested that Ground/Obstacles do NOT cause Game Over.
            // We only care about Dark Clouds for mortality.
            return; 
        }

        // DEBUG: Print other collisions
        Debug.Log($"[COLLISION] Santa hit: '{name}' (Tag: {tag})");
        
        // 2. Determine behavior based on object type
        bool isDarkCloud = hitObject.GetComponent<PeriodicAnimator>() != null || name.Contains("Dark");

        if (isDarkCloud)
        {
            Debug.Log("[DIAGNOSTICS] Santa hit Dark Cloud - Starting Shock Animation.");
            if (loopSource != null) loopSource.Stop();
            
            if (sfxSource != null && shockClip != null)
            {
                sfxSource.PlayOneShot(shockClip);
            }
            
            StartCoroutine(PlayShockAndGameOver());
        }
    }

    private System.Collections.IEnumerator PlayShockAndGameOver()
    {
        isHandlingGameOver = true;
        
        // 1. Play Animation
        if (santaAnimator != null)
        {
            santaAnimator.SetTrigger(shockTriggerName);
        }

        // 2. Disable Input (handled in Update) but KEEP MOVING forward
        // this.enabled = false; <--- REMOVED to allow motion

        // 3. Wait for animation to finish
        yield return new WaitForSeconds(shockLimitDuration);

        // 4. Trigger actual Game Over
        GameOver();
    }

    private void GameOver()
    {
        if (GameManager.Instance != null)
        {
            GameManager.Instance.GameOver();
        }
    }

    private bool IsDropPointer(Vector2 position, int pointerId)
    {
        if (position.x <= Screen.width * 0.5f) return false;
        if (EventSystem.current == null) return true;

        var eventData = new PointerEventData(EventSystem.current)
        {
            position = position,
            pointerId = pointerId
        };
        pointerHits.Clear();
        EventSystem.current.RaycastAll(eventData, pointerHits);
        foreach (RaycastResult result in pointerHits)
        {
            if (result.gameObject.GetComponentInParent<Selectable>() != null ||
                result.gameObject.GetComponentInParent<SimpleJoystick>() != null)
                return false;
        }
        return true;
    }

    void DropGift()
    {
        if (giftPrefab != null && dropPoint != null)
        {
            if (santaAnimator != null && santaAnimator.HasState(0, DropAnimation))
                santaAnimator.Play(DropAnimation, 0, 0f);

            GameObject gift = Instantiate(giftPrefab, dropPoint.position, Quaternion.identity);
            
            // Randomize size based on settings
            float randomScale = Random.Range(Mathf.Min(minGiftScale, maxGiftScale),
                                             Mathf.Max(minGiftScale, maxGiftScale));
            gift.transform.localScale = new Vector3(randomScale, randomScale, 1f);
            if (gift.TryGetComponent(out Rigidbody2D giftBody))
                giftBody.interpolation = RigidbodyInterpolation2D.Interpolate;

            // Play drop sound
            if (sfxSource != null && dropClip != null)
            {
                sfxSource.PlayOneShot(dropClip);
            }
            else if (AudioManager.Instance != null && dropClip != null)
            {
                AudioManager.Instance.PlaySFX(dropClip);
            }
        }
    }

    public void ResetState()
    {
        isHandlingGameOver = false;
        this.enabled = true;
        verticalInput = 0f;
        dropRequested = false;
        outOfBoundsTimer = 0f;
        if (flightBody != null)
        {
            flightBody.velocity = Vector2.zero;
            flightBody.angularVelocity = 0f;
            flightBody.rotation = 0f;
        }
        
        // Reset rotation if stuck in shock
        transform.rotation = Quaternion.identity;
        
        // Sync audio volumes with current settings
        SyncAudioVolumes();
        
        if (santaAnimator != null)
        {
            santaAnimator.ResetTrigger(shockTriggerName);
            santaAnimator.Play("Base Layer.santa", 0, 0f);
        }
        // Reset audio if it was stopped
        if (loopSource != null && loopClip != null)
        {
            loopSource.clip = loopClip;
            loopSource.loop = true;
            loopSource.Play();
        }
        
        Debug.Log("Santa State Reset!");
    }

    public void PlayCollectSound(AudioClip clip)
    {
        if (sfxSource != null && clip != null)
        {
            sfxSource.PlayOneShot(clip);
        }
    }

    public void SetSpeedMultiplier(float multiplier)
    {
        moveSpeed = originalMoveSpeed * multiplier;
        Debug.Log($"[SantaController] Speed updated to {moveSpeed} (Multiplier: {multiplier})");
    }
}
