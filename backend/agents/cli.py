"""
CLI tool to run agents from the command line.
"""
import click
import json
import sys
import os

# Add parent directory to path to allow imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.idea_generator import generate_project_idea
from agents.questions import generate_questions
from agents.roadmap import generate_roadmap
from agents.task_helper import get_task_help
from agents.progress_checker import check_task_progress


@click.group()
def cli():
    """CLI tool to run various AI agents."""
    pass


@cli.command()
@click.option('--level', type=click.Choice(['beginner', 'intermediate', 'advanced']), 
            default='beginner', help='Difficulty level for the project idea')
def idea(level):
    """Generate a project idea."""
    click.echo(f"Generating {level} level project idea...")
    result = generate_project_idea(level=level)
    click.echo(f"\nTitle: {result.title}")
    click.echo(f"Description: {result.description}")


@cli.command()
@click.option('--description', '-d', required=True, help='Project description')
def questions(description):
    """Generate clarifying questions for a project."""
    click.echo("Generating clarifying questions...")
    result = generate_questions(project_description=description)
    click.echo("\nGenerated Questions:")
    for question, choices in result.questions_with_choices.items():
        click.echo(f"\nQ: {question}")
        for i, choice in enumerate(choices, 1):
            click.echo(f"  {i}. {choice}")


@cli.command()
@click.option('--description', '-d', required=True, help='Project description')
@click.option('--qa-pairs', '-q', default=None, help='QA pairs as JSON string (optional)')
def roadmap(description, qa_pairs):
    """Generate a roadmap for a project."""
    click.echo("Generating roadmap...")
    
    qa_dict = None
    if qa_pairs:
        try:
            qa_dict = json.loads(qa_pairs)
        except json.JSONDecodeError:
            click.echo("Warning: Invalid JSON for qa-pairs, ignoring...")
    
    result = generate_roadmap(description=description, qa_pairs=qa_dict)
    
    click.echo("\n" + "="*50)
    click.echo("ROADMAP")
    click.echo("="*50)
    
    for i, module in enumerate(result, 1):
        click.echo(f"\n{i}. {module.name}")
        click.echo(f"   {module.description}")
        if module.tasks:
            click.echo("   Tasks:")
            for task in module.tasks:
                click.echo(f"     - {task}")
        if module.sub_modules:
            click.echo("   Sub-modules:")
            for sub in module.sub_modules:
                click.echo(f"     * {sub.name}: {sub.description}")


@cli.command()
@click.option('--task', '-t', required=True, help='Task description')
@click.option('--title', required=True, help='Project title')
@click.option('--description', '-d', required=True, help='Project description')
def help(task, title, description):
    """Get help for completing a specific task."""
    click.echo(f"Generating help for task: {task}...")
    result = get_task_help(
        task_description=task,
        project_title=title,
        project_description=description
    )
    
    click.echo("\n" + "="*50)
    click.echo("TASK HELP")
    click.echo("="*50)
    
    click.echo(f"\nOverview: {result.overview}")
    
    click.echo("\nSteps:")
    for i, step in enumerate(result.steps, 1):
        click.echo(f"  {i}. {step}")
    
    if result.code_examples:
        click.echo("\nCode Examples:")
        for example in result.code_examples:
            click.echo(f"\n  Language: {example.get('language', 'Unknown')}")
            click.echo(f"  Code:\n{example.get('code', '')}")
    
    if result.resources:
        click.echo("\nResources:")
        for resource in result.resources:
            click.echo(f"  - {resource.get('title', 'Untitled')}: {resource.get('url', '#')}")
    
    if result.tips:
        click.echo("\nTips:")
        for tip in result.tips:
            click.echo(f"  - {tip}")


@cli.command()
@click.option('--task', '-t', required=True, help='Task description to check')
@click.option('--commits', '-c', required=True, help='Commit messages as JSON string')
@click.option('--files', '-f', required=True, help='Files changed as JSON string')
def progress(task, commits, files):
    """Check task progress based on commits and file changes."""
    click.echo(f"Checking progress for task: {task}...")
    
    try:
        commits_data = json.loads(commits)
    except json.JSONDecodeError:
        click.echo("Error: Invalid JSON for commits")
        sys.exit(1)
    
    try:
        files_changed = json.loads(files)
    except json.JSONDecodeError:
        click.echo("Error: Invalid JSON for files")
        sys.exit(1)
    
    result = check_task_progress(
        task_description=task,
        commits_data=commits_data,
        files_changed=files_changed
    )
    
    click.echo("\n" + "="*50)
    click.echo("PROGRESS CHECK RESULT")
    click.echo("="*50)
    
    status = "COMPLETED" if result.task_completed else "NOT COMPLETED"
    click.echo(f"\nStatus: {status}")
    click.echo(f"Confidence: {result.confidence:.2f}")
    click.echo(f"\nReasoning: {result.reasoning}")
    
    if result.relevant_commits:
        click.echo("\nRelevant Commits:")
        for commit in result.relevant_commits:
            click.echo(f"  - {commit}")


if __name__ == '__main__':
    cli()
