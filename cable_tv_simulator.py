#!/usr/bin/env python3
"""
Cable TV Simulator - A realistic cable TV experience in Python
Features: Channel surfing, program guide, recording, favorites, and more
"""

import os
import sys
import time
import random
from datetime import datetime, timedelta
from enum import Enum
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass


class ContentType(Enum):
    """Types of TV content"""
    NEWS = "NEWS"
    SPORTS = "SPORTS"
    MOVIE = "MOVIE"
    REALITY = "REALITY"
    COMEDY = "COMEDY"
    DRAMA = "DRAMA"
    DOCUMENTARY = "DOCUMENTARY"
    EDUCATIONAL = "EDUCATIONAL"
    KIDS = "KIDS"
    MUSIC = "MUSIC"


@dataclass
class Program:
    """Represents a TV program"""
    title: str
    content_type: ContentType
    duration: int  # in minutes
    rating: str  # G, PG, PG-13, R, TV-14, etc.
    description: str
    start_time: datetime
    end_time: Optional[datetime] = None

    def __post_init__(self):
        if self.end_time is None:
            self.end_time = self.start_time + timedelta(minutes=self.duration)

    def is_active(self, check_time: datetime) -> bool:
        """Check if program is currently airing"""
        return self.start_time <= check_time < self.end_time

    def get_progress(self, current_time: datetime) -> float:
        """Get viewing progress (0-100%)"""
        if not self.is_active(current_time):
            return 0.0
        elapsed = (current_time - self.start_time).total_seconds()
        total = (self.end_time - self.start_time).total_seconds()
        return (elapsed / total) * 100


@dataclass
class Channel:
    """Represents a TV channel"""
    number: int
    name: str
    call_sign: str
    content_type: ContentType
    hd: bool = True

    def __str__(self):
        hd_label = "HD" if self.hd else "SD"
        return f"Ch. {self.number:3d} | {self.name:20s} ({self.call_sign:6s}) [{hd_label}]"


class ProgramGuide:
    """Manages the TV program schedule"""

    def __init__(self):
        self.programs: Dict[int, List[Program]] = {}
        self._generate_sample_programs()

    def _generate_sample_programs(self):
        """Generate sample programs for all channels"""
        now = datetime.now()
        
        program_templates = {
            ContentType.NEWS: [
                ("Morning News", "Morning news broadcast with weather and traffic"),
                ("Midday Report", "Latest news updates from around the world"),
                ("Evening News", "Prime time news with analysis and features"),
                ("Night News", "Late night news wrap-up"),
            ],
            ContentType.SPORTS: [
                ("Basketball Tonight", "Live NBA game coverage"),
                ("Football Hour", "College football highlights and analysis"),
                ("Sports Center", "Daily sports news and highlights"),
                ("Live Soccer", "International soccer match"),
            ],
            ContentType.MOVIE: [
                ("Action Adventure", "Thrilling action-packed adventure film"),
                ("Romantic Comedy", "Feel-good romantic comedy"),
                ("Sci-Fi Thriller", "Mind-bending science fiction thriller"),
                ("Drama Film", "Critically acclaimed drama"),
            ],
            ContentType.REALITY: [
                ("Reality House", "Drama unfolds in a shared house"),
                ("Cooking Competition", "Chefs compete for the grand prize"),
                ("Talent Show", "Contestants showcase their talents"),
                ("Survival Challenge", "Contestants battle the elements"),
            ],
            ContentType.COMEDY: [
                ("Comedy Night", "Stand-up comedy special"),
                ("Sitcom Reruns", "Classic situation comedy episodes"),
                ("Comedy Hour", "Hilarious comedy sketches"),
                ("Laugh Track", "Funny moments and bloopers"),
            ],
            ContentType.DRAMA: [
                ("Prime Drama Series", "Award-winning drama series"),
                ("Crime Investigation", "Detective mystery series"),
                ("Medical Drama", "Hospital drama series"),
                ("Historical Epic", "Epic historical drama"),
            ],
        }

        for channel_num in range(1, 101):
            self.programs[channel_num] = []
            content_type = random.choice(list(ContentType))
            
            # Generate 24 hours of programming
            current = now.replace(hour=6, minute=0, second=0, microsecond=0)
            
            for _ in range(12):  # 12 programs per day
                if content_type in program_templates:
                    title, desc = random.choice(program_templates[content_type])
                else:
                    title = f"Program {_}"
                    desc = "Regular programming"
                
                duration = random.randint(30, 120)
                rating = random.choice(["G", "PG", "PG-13", "R", "TV-14", "TV-MA"])
                
                program = Program(
                    title=title,
                    content_type=content_type,
                    duration=duration,
                    rating=rating,
                    description=desc,
                    start_time=current
                )
                self.programs[channel_num].append(program)
                current += timedelta(minutes=duration)

    def get_current_program(self, channel_num: int, check_time: Optional[datetime] = None) -> Optional[Program]:
        """Get the currently airing program on a channel"""
        if check_time is None:
            check_time = datetime.now()
        
        if channel_num not in self.programs:
            return None
        
        for program in self.programs[channel_num]:
            if program.is_active(check_time):
                return program
        return None

    def get_upcoming_programs(self, channel_num: int, count: int = 3, 
                            check_time: Optional[datetime] = None) -> List[Program]:
        """Get upcoming programs on a channel"""
        if check_time is None:
            check_time = datetime.now()
        
        if channel_num not in self.programs:
            return []
        
        upcoming = []
        for program in self.programs[channel_num]:
            if program.start_time >= check_time:
                upcoming.append(program)
                if len(upcoming) >= count:
                    break
        return upcoming


class TV:
    """Main TV class with channel management and viewing"""

    def __init__(self):
        self.is_on = False
        self.current_channel = 1
        self.volume = 30
        self.favorite_channels: set = {2, 4, 7, 10, 50}
        self.recorded_programs: List[Tuple[Program, Channel]] = []
        self.program_guide = ProgramGuide()
        self.channels = self._create_channels()
        self.signal_quality = 95  # 0-100%
        self.muted = False
        self.input_mode = "Cable"  # Cable, HDMI1, HDMI2, Component, etc.

    def _create_channels(self) -> Dict[int, Channel]:
        """Create cable TV channels"""
        channel_data = [
            (1, "News Network", "NEWSNET", ContentType.NEWS),
            (2, "Sports Central", "SPORTNET", ContentType.SPORTS),
            (3, "HBO", "HBO", ContentType.MOVIE),
            (4, "ESPN", "ESPN", ContentType.SPORTS),
            (5, "Discovery", "DISC", ContentType.DOCUMENTARY),
            (6, "Comedy Central", "COMEDY", ContentType.COMEDY),
            (7, "Cartoon Network", "CARTOON", ContentType.KIDS),
            (8, "MTV Music", "MTV", ContentType.MUSIC),
            (9, "HBO Max", "HBOMAX", ContentType.MOVIE),
            (10, "CNN", "CNN", ContentType.NEWS),
            (11, "AMC", "AMC", ContentType.DRAMA),
            (12, "TNT", "TNT", ContentType.SPORTS),
            (15, "PBS", "PBS", ContentType.EDUCATIONAL),
            (20, "History Channel", "HISTORY", ContentType.DOCUMENTARY),
            (50, "Premium Movies", "PREMIUM", ContentType.MOVIE),
            (100, "Test Pattern", "TEST", ContentType.EDUCATIONAL),
        ]
        
        channels = {}
        for num, name, call_sign, content_type in channel_data:
            channels[num] = Channel(num, name, call_sign, content_type, hd=True)
        
        return channels

    def power_on(self):
        """Turn on the TV"""
        if not self.is_on:
            self.is_on = True
            return "TV is turning on..."

    def power_off(self):
        """Turn off the TV"""
        if self.is_on:
            self.is_on = False
            return "TV is shutting down..."

    def change_channel(self, channel_num: int) -> str:
        """Change to a different channel"""
        if not self.is_on:
            return "TV is off. Turn it on first."
        
        if channel_num not in self.channels:
            return f"Channel {channel_num} does not exist."
        
        self.current_channel = channel_num
        return f"Tuning to {self.get_current_channel_info()}"

    def volume_up(self):
        """Increase volume"""
        if self.volume < 100:
            self.volume += 1
            return f"Volume: {self.volume}"
        return f"Volume: {self.volume} (max)"

    def volume_down(self):
        """Decrease volume"""
        if self.volume > 0:
            self.volume -= 1
            return f"Volume: {self.volume}"
        return f"Volume: {self.volume} (min)"

    def set_volume(self, level: int) -> str:
        """Set volume to specific level"""
        if 0 <= level <= 100:
            self.volume = level
            self.muted = False
            return f"Volume: {self.volume}"
        return f"Volume must be between 0 and 100"

    def toggle_mute(self) -> str:
        """Toggle mute on/off"""
        self.muted = not self.muted
        status = "ON" if not self.muted else "MUTED"
        return f"Sound: {status}"

    def set_favorite(self, channel_num: int) -> str:
        """Add channel to favorites"""
        if channel_num in self.channels:
            self.favorite_channels.add(channel_num)
            return f"Channel {channel_num} added to favorites"
        return f"Channel {channel_num} does not exist"

    def get_favorite_channels(self) -> List[int]:
        """Get list of favorite channels"""
        return sorted(list(self.favorite_channels))

    def record_program(self) -> str:
        """Record current program"""
        if not self.is_on:
            return "TV is off"
        
        program = self.program_guide.get_current_program(self.current_channel)
        if program:
            channel = self.channels[self.current_channel]
            self.recorded_programs.append((program, channel))
            return f"Recording '{program.title}' on {channel.name}..."
        return "No program currently airing"

    def get_recorded_programs(self) -> List[Tuple[Program, Channel]]:
        """Get list of recorded programs"""
        return self.recorded_programs

    def get_current_channel_info(self) -> str:
        """Get current channel information"""
        if self.current_channel not in self.channels:
            return "No channel info"
        
        channel = self.channels[self.current_channel]
        return str(channel)

    def display_channel_info(self) -> str:
        """Display detailed current channel and program info"""
        if not self.is_on:
            return "TV is off"
        
        channel = self.channels.get(self.current_channel)
        program = self.program_guide.get_current_program(self.current_channel)
        
        info = f"\n{'='*60}\n"
        info += f"  CABLE TV SIMULATOR - Now Viewing\n"
        info += f"{'='*60}\n"
        info += f"Channel:     {channel.number:3d} | {channel.name:20s}\n"
        info += f"Call Sign:   {channel.call_sign}\n"
        info += f"Resolution:  {'1080p HD' if channel.hd else 'SD'}\n"
        info += f"Signal:      {self.signal_quality}%\n"
        info += f"Volume:      {self.volume}{'[MUTED]' if self.muted else ''}\n"
        
        if program:
            progress = program.get_progress(datetime.now())
            progress_bar = self._create_progress_bar(progress)
            
            info += f"\n{'─'*60}\n"
            info += f"Current Program:\n"
            info += f"{'─'*60}\n"
            info += f"Title:       {program.title}\n"
            info += f"Type:        {program.content_type.value}\n"
            info += f"Rating:      {program.rating}\n"
            info += f"Duration:    {program.duration} minutes\n"
            info += f"Description: {program.description}\n"
            info += f"Start Time:  {program.start_time.strftime('%I:%M %p')}\n"
            info += f"End Time:    {program.end_time.strftime('%I:%M %p')}\n"
            info += f"Progress:    {progress_bar} {progress:.1f}%\n"
        
        upcoming = self.program_guide.get_upcoming_programs(self.current_channel, count=2)
        if upcoming:
            info += f"\n{'─'*60}\n"
            info += f"Upcoming Programs:\n"
            info += f"{'─'*60}\n"
            for i, prog in enumerate(upcoming, 1):
                info += f"{i}. {prog.title} ({prog.content_type.value})\n"
                info += f"   {prog.start_time.strftime('%I:%M %p')} - {prog.end_time.strftime('%I:%M %p')}\n"
        
        info += f"\n{'='*60}\n"
        return info

    def _create_progress_bar(self, progress: float, width: int = 40) -> str:
        """Create a visual progress bar"""
        filled = int(width * progress / 100)
        bar = "█" * filled + "░" * (width - filled)
        return f"[{bar}]"

    def display_guide(self, channel_num: int) -> str:
        """Display program guide for a channel"""
        if channel_num not in self.channels:
            return "Channel does not exist"
        
        channel = self.channels[channel_num]
        programs = self.program_guide.programs.get(channel_num, [])
        
        guide = f"\n{'='*70}\n"
        guide += f"  PROGRAM GUIDE - {channel.name} (Ch. {channel_num})\n"
        guide += f"{'='*70}\n"
        guide += f"{'Time':<12} {'Title':<30} {'Type':<15} {'Rating':<6}\n"
        guide += f"{'-'*70}\n"
        
        for program in programs[:8]:  # Show first 8 programs
            time_str = program.start_time.strftime('%I:%M %p')
            title = program.title[:28]
            prog_type = program.content_type.value[:13]
            
            guide += f"{time_str:<12} {title:<30} {prog_type:<15} {program.rating:<6}\n"
        
        guide += f"{'='*70}\n"
        return guide

    def display_favorites(self) -> str:
        """Display favorite channels"""
        fav = f"\n{'='*50}\n"
        fav += f"  FAVORITE CHANNELS\n"
        fav += f"{'='*50}\n"
        
        for ch_num in self.get_favorite_channels():
            if ch_num in self.channels:
                channel = self.channels[ch_num]
                program = self.program_guide.get_current_program(ch_num)
                prog_info = f": {program.title}" if program else ": No program"
                fav += f"{str(channel)}{prog_info}\n"
        
        fav += f"{'='*50}\n"
        return fav


class TVRemote:
    """Interactive TV remote control"""

    def __init__(self, tv: TV):
        self.tv = tv
        self.commands = {
            'power': self._power,
            'on': self._power_on,
            'off': self._power_off,
            'ch': self._change_channel,
            'channel': self._change_channel,
            'vol': self._set_volume,
            'volume': self._set_volume,
            'up': self._volume_up,
            'down': self._volume_down,
            'mute': self._toggle_mute,
            'fav': self._set_favorite,
            'favorite': self._set_favorite,
            'favorites': self._show_favorites,
            'record': self._record,
            'info': self._show_info,
            'guide': self._show_guide,
            'recorded': self._show_recorded,
            'channels': self._show_channels,
            'help': self._show_help,
            'quit': self._quit,
        }

    def _power(self):
        if self.tv.is_on:
            print(self.tv.power_off())
        else:
            print(self.tv.power_on())
            time.sleep(1)
            print("📺 Cable TV Simulator Ready!")

    def _power_on(self):
        print(self.tv.power_on())
        time.sleep(1)
        print("📺 Cable TV Simulator Ready!")

    def _power_off(self):
        print(self.tv.power_off())

    def _change_channel(self, args):
        if args:
            try:
                ch = int(args[0])
                print(self.tv.change_channel(ch))
            except ValueError:
                print("Invalid channel number")
        else:
            print("Usage: ch <channel_number>")

    def _set_volume(self, args):
        if args:
            try:
                vol = int(args[0])
                print(self.tv.set_volume(vol))
            except ValueError:
                print("Invalid volume level")
        else:
            print("Usage: volume <0-100>")

    def _volume_up(self):
        print(self.tv.volume_up())

    def _volume_down(self):
        print(self.tv.volume_down())

    def _toggle_mute(self):
        print(self.tv.toggle_mute())

    def _set_favorite(self, args):
        if args:
            try:
                ch = int(args[0])
                print(self.tv.set_favorite(ch))
            except ValueError:
                print("Invalid channel number")
        else:
            print("Usage: fav <channel_number>")

    def _show_favorites(self):
        print(self.tv.display_favorites())

    def _record(self):
        print(self.tv.record_program())

    def _show_info(self):
        print(self.tv.display_channel_info())

    def _show_guide(self, args=None):
        ch = self.tv.current_channel
        if args:
            try:
                ch = int(args[0])
            except ValueError:
                pass
        print(self.tv.display_guide(ch))

    def _show_recorded(self):
        recorded = self.tv.get_recorded_programs()
        if not recorded:
            print("\nNo recordings yet.\n")
            return
        
        display = "\n" + "="*60 + "\n"
        display += "  RECORDED PROGRAMS\n"
        display += "="*60 + "\n"
        for i, (program, channel) in enumerate(recorded, 1):
            display += f"{i}. {program.title}\n"
            display += f"   Channel: {channel.name}\n"
            display += f"   Duration: {program.duration} minutes\n"
            display += f"   Recorded: {program.start_time.strftime('%m/%d/%Y %I:%M %p')}\n\n"
        display += "="*60 + "\n"
        print(display)

    def _show_channels(self):
        channels_display = "\n" + "="*50 + "\n"
        channels_display += "  AVAILABLE CHANNELS\n"
        channels_display += "="*50 + "\n"
        
        for ch_num in sorted(self.tv.channels.keys()):
            channel = self.tv.channels[ch_num]
            fav_marker = "★" if ch_num in self.tv.favorite_channels else " "
            channels_display += f"{fav_marker} {str(channel)}\n"
        
        channels_display += "="*50 + "\n"
        print(channels_display)

    def _show_help(self):
        help_text = """
╔════════════════════════════════════════════════════════════════╗
║           CABLE TV SIMULATOR - COMMAND REFERENCE              ║
╚════════════════════════════════════════════════════════════════╝

POWER CONTROL:
  power, on, off              Toggle or set TV power

CHANNEL NAVIGATION:
  ch <number>                 Change to specific channel
  channels                    Show all available channels
  up                         Volume up (also scrolls up in menus)
  down                       Volume down (also scrolls down in menus)

VOLUME CONTROL:
  volume <0-100>             Set volume level
  mute                       Toggle mute on/off

FAVORITES:
  fav <channel_num>          Add channel to favorites
  favorites                  Show favorite channels

RECORDING & GUIDE:
  record                     Record current program
  recorded                   Show recorded programs
  guide [channel]            Show program guide
  info                       Show current program info

SYSTEM:
  help                       Show this help message
  quit, exit                 Exit simulator

EXAMPLES:
  ch 50                      Go to channel 50
  volume 50                  Set volume to 50%
  mute                       Toggle mute
  fav 2                      Add channel 2 to favorites
  guide 4                    Show guide for channel 4
  record                     Record current program

════════════════════════════════════════════════════════════════
"""
        print(help_text)

    def _quit(self):
        if self.tv.is_on:
            self.tv.power_off()
        print("\n👋 Thanks for using Cable TV Simulator!")
        sys.exit(0)

    def execute(self, user_input: str):
        """Execute a command from user input"""
        parts = user_input.strip().lower().split()
        if not parts:
            return
        
        command = parts[0]
        args = parts[1:]
        
        if command in ['exit', 'quit']:
            self._quit()
        elif command in self.commands:
            handler = self.commands[command]
            if args and command not in ['on', 'off', 'up', 'down', 'mute', 'record', 'info', 'recorded', 'channels', 'help', 'favorites']:
                handler(args)
            else:
                handler()
        else:
            print(f"Unknown command: {command}. Type 'help' for available commands.")


def main():
    """Main entry point"""
    tv = TV()
    remote = TVRemote(tv)
    
    print("\n" + "="*60)
    print("  🎬 CABLE TV SIMULATOR 2026 🎬")
    print("="*60)
    print("\nType 'help' for available commands or 'power' to turn on the TV.")
    print("="*60 + "\n")
    
    tv.power_on()
    time.sleep(1)
    
    while True:
        try:
            user_input = input("\n📺 > ").strip()
            if user_input:
                remote.execute(user_input)
        except KeyboardInterrupt:
            print("\n")
            remote._quit()
        except Exception as e:
            print(f"Error: {e}")


if __name__ == "__main__":
    main()
